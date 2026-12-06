# ML Service (Member 2)

Runs on port 8001. Endpoints: POST /predict-intent, POST /predict-risk, GET /health.

## Setup
| Task | Mac | Windows |
|---|---|---|
| Create venv | python3.11 -m venv venv | py -3.11 -m venv venv |
| Activate | source venv/bin/activate | venv\Scripts\activate |
| Install | pip install -r requirements.txt | same |

## Run
uvicorn app.main:app --port 8001

Test in the browser: http://127.0.0.1:8001/docs

## Retrain
python training/build_intent_data.py
python training/train_intent.py
python training/data_gen.py
--------------------------------------------------------------
## Day 3 additions
- app/risk_model.py: model pipeline, formula, occlusion-based explanations
- Train risk model:   python -m training.train_risk
- Demo check:         python -m training.check_demo
- Evaluation:         python -m training.evaluate   (writes reports/metrics.csv and PNG charts)
- Risk model: Gradient Boosting on 8 features. "score" is never a feature.
- top_factors: occlusion method. Each feature is replaced by a harmless value, and the features
  causing the largest drop in expected risk are reported.
- If artifacts/risk_model.pkl is missing, /predict-risk falls back to the reference formula.
------------------------------------------------------------------------------------------------------
## Day 4 additions
- app/anomaly.py + training/train_anomaly.py: Isolation Forest trained on NORMAL lab-API responses
  (inputs: status, log response size, field count, PII count), plus a range check for values far
  outside normal traffic. Final score is the higher of the two. Score 0-1, above 0.5 means more
  unusual than anything seen in normal traffic.
- POST /anomaly-score  body {"responses":[{status,response_size,field_count,latency_ms,pii_count},...]}
  returns {"scores":[...], "max_score": x}
- Train: python -m training.train_anomaly   (needs data/response_features*.csv copied from scanner-service)
## Day 5 additions
- python -m training.eval_intent     intent accuracy on manual + hard sets, agent sentences -> reports/intent_eval.md
- python -m training.edge_cases      risk model edge cases -> reports/edge_cases.md
- python -m training.ablation        one-input-removed experiment -> reports/ablation.csv/png
- MODEL_CARD.md                      one-page summary of all three models
- reports/REPORT_M2_DRAFT.md         draft of the ML report sections
Run these from inside ml-service with the venv active.