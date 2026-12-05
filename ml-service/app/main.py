from pathlib import Path
from typing import List

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from . import anomaly, risk_model

BASE = Path(__file__).resolve().parent.parent
app = FastAPI(title="AgentGuard ML Service")

intent_model = joblib.load(BASE / "artifacts" / "intent_model.pkl")
risk = risk_model.load_model()          # None if artifacts/risk_model.pkl does not exist
anomaly_bundle = anomaly.load()         # None if artifacts/anomaly_model.pkl does not exist
print("[ml] risk model:", "trained model loaded" if risk else "NOT FOUND, using formula fallback")
print("[ml] anomaly model:", "loaded" if anomaly_bundle else "NOT FOUND")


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


class ResponseFeatures(BaseModel):
    status: int
    response_size: int
    field_count: int
    latency_ms: float = 0.0
    pii_count: int = 0


class AnomalyIn(BaseModel):
    responses: List[ResponseFeatures]


@app.get("/health")
def health():
    return {"status": "ok",
            "risk_model": "trained" if risk else "formula-fallback",
            "anomaly_model": "loaded" if anomaly_bundle else "missing"}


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

    contrib = risk_model.formula_contributions(features)
    level = risk_model.formula_level(sum(contrib.values()))
    top = [k for k, v in sorted(contrib.items(), key=lambda kv: -kv[1]) if v > 0][:3]
    probs = {lvl: 0.0 for lvl in risk_model.LEVELS}
    probs[level] = 1.0
    return {"risk": level, "probs": probs, "top_factors": top}


@app.post("/anomaly-score")
def anomaly_score(b: AnomalyIn):
    if anomaly_bundle is None:
        raise HTTPException(status_code=503, detail="Anomaly model not trained yet")
    if not b.responses:
        return {"scores": [], "max_score": 0.0}
    df = pd.DataFrame([r.model_dump() for r in b.responses])
    scores = [round(float(x), 3) for x in anomaly.score(anomaly_bundle, df)]
    return {"scores": scores, "max_score": max(scores)}