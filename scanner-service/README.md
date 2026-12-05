# Scanner + Lab API ( Amjad Ali )
# Scanner Service + Lab API (Member 3)

- Lab vulnerable API: port 8003 (INTENTIONALLY INSECURE, local demo only)
- Scanner: port 8002. Endpoints: GET /api-profile/{api_id}, POST /scan/{api_id}, GET /health

## Setup
| Task | Mac | Windows |
|---|---|---|
| Create venv | python3.11 -m venv venv | py -3.11 -m venv venv |
| Activate | source venv/bin/activate | venv\Scripts\activate |
| Install | pip install -r requirements.txt | same |

## Run (two terminals, both inside scanner-service, venv active)
1. uvicorn labapi.main:app --port 8003
2. uvicorn scanner.main:app --port 8002

Test: http://127.0.0.1:8002/docs

## Safety
The scanner only scans 127.0.0.1 / localhost. Never scan systems you do not own.
-----------------------------------------------------------------------

## Day 3 additions
- scanner/detectors.py: PII (email, phone, card with Luhn check) and secret (API keys, JWT) detection
- Shadow endpoint discovery: probes common paths not listed in the OpenAPI spec
- Feature data for the anomaly model (lab API must be running):
  python -m scanner.collect_features
  -> response_features.csv (normal traffic), response_features_probe.csv (unusual traffic)


- Detector self-test: python -m scanner.test_detectors
-----------------------------------------------------------------------
## Day 4 additions
- Anomaly score now comes from the ML service (POST http://127.0.0.1:8001/anomaly-score).
  If the ML service is down or answers badly, the scanner keeps working with a placeholder
  score of 0.72 and marks "anomaly_source": "placeholder".
- scanner/features.py: turns an HTTP response into the 5 features the anomaly model uses
- scanner/ml_client.py: calls the ML service, never raises
- Profile has two extra fields: anomaly_source ("model" or "placeholder") and anomaly_by_endpoint
## Start order (4 terminals)
1. uvicorn labapi.main:app --port 8003        (scanner-service)
2. uvicorn app.main:app --port 8001           (ml-service)
3. uvicorn scanner.main:app --port 8002       (scanner-service)
4. Spring Boot backend on 8080 (lead)
After starting everything, run POST /scan/lab_api once so the profile uses the real anomaly score.

