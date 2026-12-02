from pathlib import Path
from typing import Dict, List

import joblib
from fastapi import FastAPI
from pydantic import BaseModel

BASE = Path(__file__).resolve().parent.parent
app = FastAPI(title="AgentGuard ML Service")

intent_model = joblib.load(BASE / "artifacts" / "intent_model.pkl")

INTENT_WEIGHT = {"READ": 0.0, "WRITE": 1.0, "TRANSFER": 1.5, "EXECUTE": 2.0, "DELETE": 2.5}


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
    return {"status": "ok"}


@app.post("/predict-intent")
def predict_intent(body: IntentIn):
    probs = intent_model.predict_proba([body.task_text])[0]
    idx = probs.argmax()
    return {"intent": str(intent_model.classes_[idx]), "confidence": round(float(probs[idx]), 3)}


# TEMPORARY: formula-based risk. Day 3 replaces this with the trained model.
@app.post("/predict-risk")
def predict_risk(b: RiskIn):
    contrib: Dict[str, float] = {
        f"tool_privilege={b.tool_privilege}": 1.0 * b.tool_privilege,
        f"action_impact={b.action_impact}": 1.2 * b.action_impact,
        f"data_sensitivity={b.data_sensitivity}": 1.5 * b.data_sensitivity,
        f"api_risk={b.api_risk}": 3.0 * b.api_risk,
        f"external_destination={b.external_destination}": 1.5 * b.external_destination,
        f"prior_denials={b.prior_denials}": 0.5 * min(b.prior_denials, 3),
        f"lower_privilege_alt_exists={b.lower_privilege_alt_exists}": 2.0 * b.lower_privilege_alt_exists,
        f"intent={b.intent}": INTENT_WEIGHT.get(b.intent, 0.0),
    }
    score = sum(contrib.values())
    risk = "CRITICAL" if score >= 13 else "HIGH" if score >= 9 else "MEDIUM" if score >= 5 else "LOW"
    top: List[str] = [k for k, v in sorted(contrib.items(), key=lambda kv: -kv[1]) if v > 0][:3]
    probs = {"LOW": 0.0, "MEDIUM": 0.0, "HIGH": 0.0, "CRITICAL": 0.0}
    probs[risk] = 1.0
    return {"risk": risk, "probs": probs, "top_factors": top}