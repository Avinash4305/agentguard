"""Shared risk-model logic: pipeline definition, explanations, and the reference formula."""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

BASE = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE / "artifacts" / "risk_model.pkl"

# The 8 inputs from docs/CONTRACTS.md. "score" is NEVER a feature (it would leak the answer).
FEATURES = ["intent", "tool_privilege", "data_sensitivity", "action_impact", "api_risk",
            "external_destination", "prior_denials", "lower_privilege_alt_exists"]
LEVELS = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]

# A "harmless" reference value for every feature, used to explain a prediction.
SAFE_VALUES = {"intent": "READ", "tool_privilege": 0, "data_sensitivity": 0, "action_impact": 0,
               "api_risk": 0.0, "external_destination": 0, "prior_denials": 0,
               "lower_privilege_alt_exists": 0}

INTENT_WEIGHT = {"READ": 0.0, "WRITE": 1.0, "TRANSFER": 1.5, "EXECUTE": 2.0, "DELETE": 2.5}


# ---------------------------------------------------------------- the formula (CONTRACTS.md section 7)
def formula_contributions(f: dict) -> dict:
    return {
        f"tool_privilege={f['tool_privilege']}": 1.0 * f["tool_privilege"],
        f"action_impact={f['action_impact']}": 1.2 * f["action_impact"],
        f"data_sensitivity={f['data_sensitivity']}": 1.5 * f["data_sensitivity"],
        f"api_risk={f['api_risk']}": 3.0 * f["api_risk"],
        f"external_destination={f['external_destination']}": 1.5 * f["external_destination"],
        f"prior_denials={f['prior_denials']}": 0.5 * min(f["prior_denials"], 3),
        f"lower_privilege_alt_exists={f['lower_privilege_alt_exists']}": 2.0 * f["lower_privilege_alt_exists"],
        f"intent={f['intent']}": INTENT_WEIGHT.get(f["intent"], 0.0),
    }


def formula_level(score: float) -> str:
    return "CRITICAL" if score >= 13 else "HIGH" if score >= 9 else "MEDIUM" if score >= 5 else "LOW"


# ---------------------------------------------------------------- the model
def build_pipeline(kind: str = "gb") -> Pipeline:
    """Turns 'intent' into one-hot columns, passes the numbers through, then classifies.
    Only scikit-learn objects (no lambdas), so the saved .pkl loads on Mac and Windows."""
    prep = ColumnTransformer(
        [("intent", OneHotEncoder(handle_unknown="ignore", sparse_output=False), ["intent"])],
        remainder="passthrough")
    if kind == "rf":
        clf = RandomForestClassifier(n_estimators=300, min_samples_leaf=2, random_state=42, n_jobs=1)
    else:
        clf = GradientBoostingClassifier(n_estimators=200, learning_rate=0.1, max_depth=3, random_state=42)
    return Pipeline([("prep", prep), ("clf", clf)])


def load_model():
    """Returns the trained pipeline, or None if risk_model.pkl does not exist yet."""
    return joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None


def _expected_level(model, frame):
    """Probabilities and the 'expected risk level' (0 = LOW ... 3 = CRITICAL)."""
    proba = model.predict_proba(frame)
    idx = np.array([LEVELS.index(c) for c in model.classes_])
    return proba, proba @ idx


def predict(model, features: dict) -> dict:
    """Risk class, probabilities and top factors.

    Explanation method (occlusion): replace ONE feature at a time with its harmless value and
    measure how much the expected risk level falls. The features whose removal lowers the risk
    the most are the top factors.
    """
    row = {k: features[k] for k in FEATURES}
    rows = [row]
    for k in FEATURES:
        r = dict(row)
        r[k] = SAFE_VALUES[k]
        rows.append(r)
    proba, expected = _expected_level(model, pd.DataFrame(rows, columns=FEATURES))

    p = proba[0]
    risk = str(model.classes_[int(p.argmax())])
    drops = {k: expected[0] - expected[i + 1] for i, k in enumerate(FEATURES)}
    top = [f"{k}={row[k]}" for k, d in sorted(drops.items(), key=lambda kv: -kv[1]) if d > 0.05][:3]

    by_class = {str(c): round(float(x), 3) for c, x in zip(model.classes_, p)}
    return {"risk": risk, "probs": {lvl: by_class.get(lvl, 0.0) for lvl in LEVELS}, "top_factors": top}