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
