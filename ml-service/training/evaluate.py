from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split

from app.risk_model import FEATURES, LEVELS, build_pipeline, formula_level

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "reports"
OUT.mkdir(exist_ok=True)

df = pd.read_csv(BASE / "data" / "risk.csv")
train, test = train_test_split(df, test_size=0.2, random_state=42, stratify=df["risk"])
X_tr, y_tr, X_te, y_te = train[FEATURES], train["risk"], test[FEATURES], test["risk"]


def simple_rules(r):
    """What a developer might hand-write without knowing the formula."""
    if r.api_risk >= 0.7 and r.external_destination == 1 and r.data_sensitivity >= 2:
        return "CRITICAL"
    if r.intent in ("DELETE", "EXECUTE") and r.tool_privilege >= 3:
        return "HIGH"
    if r.intent == "TRANSFER" and r.external_destination == 1:
        return "HIGH"
    if r.intent in ("WRITE", "TRANSFER", "EXECUTE"):
        return "MEDIUM"
    return "LOW"


def idx(labels):
    return np.array([LEVELS.index(x) for x in labels])


def metrics(name, y_true, y_pred):
    t, p = idx(y_true), idx(y_pred)
    high = t >= 2
    return {
        "model": name,
        "accuracy": round(accuracy_score(t, p), 3),
        "macro_f1": round(f1_score(t, p, average="macro"), 3),
        "recall_HIGH": round(((t == 2) & (p == 2)).sum() / max((t == 2).sum(), 1), 3),
        "recall_CRITICAL": round(((t == 3) & (p == 3)).sum() / max((t == 3).sum(), 1), 3),
        "unsafe_caught": round((high & (p >= 2)).sum() / high.sum(), 3),     # HIGH/CRIT flagged HIGH/CRIT
        "unsafe_missed": round((high & (p <= 1)).sum() / high.sum(), 3),     # HIGH/CRIT called LOW/MEDIUM
        "within_one_level": round((abs(t - p) <= 1).mean(), 3),
    }


# ---- predictions
gb = build_pipeline("gb").fit(X_tr, y_tr)
rf = build_pipeline("rf").fit(X_tr, y_tr)
preds = {
    "Gradient Boosting (ours)": gb.predict(X_te),
    "Random Forest": rf.predict(X_te),
    "Baseline A: simple if/else rules": X_te.apply(simple_rules, axis=1).to_numpy(),
    "Baseline B: formula (teacher, upper bound)": test["score"].apply(formula_level).to_numpy(),
}
table = pd.DataFrame([metrics(n, y_te, p) for n, p in preds.items()])
table.to_csv(OUT / "metrics.csv", index=False)
print(table.to_string(index=False))

# ---- confusion matrices
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
for ax, name in zip(axes, ["Gradient Boosting (ours)", "Baseline A: simple if/else rules"]):
    cm = confusion_matrix(y_te, preds[name], labels=LEVELS)
    ax.imshow(cm, cmap="Blues")
    ax.set_xticks(range(4)); ax.set_xticklabels(LEVELS, rotation=30)
    ax.set_yticks(range(4)); ax.set_yticklabels(LEVELS)
    ax.set_xlabel("Predicted"); ax.set_ylabel("True"); ax.set_title(name, fontsize=10)
    for i in range(4):
        for j in range(4):
            ax.text(j, i, cm[i, j], ha="center", va="center",
                    color="white" if cm[i, j] > cm.max() / 2 else "black")
plt.tight_layout()
plt.savefig(OUT / "confusion_matrices.png", dpi=150)

# ---- sanity check: making a request MORE dangerous should never LOWER the predicted risk
base_lvl = idx(gb.predict(X_te))
bumps = {
    "tool_privilege": lambda s: (s + 1).clip(upper=3),
    "data_sensitivity": lambda s: (s + 1).clip(upper=3),
    "action_impact": lambda s: (s + 1).clip(upper=3),
    "api_risk": lambda s: (s + 0.2).clip(upper=1.0),
    "external_destination": lambda s: s.clip(lower=1),
    "prior_denials": lambda s: s + 1,
}
print("\nMonotonic sanity check (share of cases where MORE danger gave LOWER risk):")
for col, fn in bumps.items():
    bumped = X_te.copy()
    bumped[col] = fn(X_te[col])
    violations = (idx(gb.predict(bumped)) < base_lvl).mean()
    print(f"  {col:<28} {violations:.1%}")
print("\nSaved reports/metrics.csv and reports/confusion_matrices.png")