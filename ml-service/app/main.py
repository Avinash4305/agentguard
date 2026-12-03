from pathlib import Path

import joblib
from fastapi import FastAPI
from pydantic import BaseModel

from . import risk_model

BASE = Path(__file__).resolve().parent.parent
app = FastAPI(title="AgentGuard ML Service")

intent_model = joblib.load(BASE / "artifacts" / "intent_model.pkl")
risk = risk_model.load_model()          # None if artifacts/risk_model.pkl does not exist
print("[ml] risk model:", "trained model loaded" if risk else "NOT FOUND, using formula fallback")


class IntentIn(BaseModel):
    task_text: str


class RiskIn(BaseModel):
    intent: str
    tool_privilege: int
    data_sensitivity: int
    action_impact: int
    api_risk: float
    external_destination: int
    prior_denials: int
    lower_privilege_alt_exists: int


@app.get("/health")
def health():
    return {"status": "ok", "risk_model": "trained" if risk else "formula-fallback"}


@app.post("/predict-intent")
def predict_intent(body: IntentIn):
    probs = intent_model.predict_proba([body.task_text])[0]
    idx = probs.argmax()
    return {"intent": str(intent_model.classes_[idx]), "confidence": round(float(probs[idx]), 3)}


@app.post("/predict-risk")
def predict_risk(b: RiskIn):
    features = b.model_dump()
    if risk is not None:
        return risk_model.predict(risk, features)

    # Fallback: reference formula (only used if the model file is missing)
    contrib = risk_model.formula_contributions(features)
    level = risk_model.formula_level(sum(contrib.values()))
    top = [k for k, v in sorted(contrib.items(), key=lambda kv: -kv[1]) if v > 0][:3]
    probs = {lvl: 0.0 for lvl in risk_model.LEVELS}
    probs[level] = 1.0
    return {"risk": level, "probs": probs, "top_factors": top}