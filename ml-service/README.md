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