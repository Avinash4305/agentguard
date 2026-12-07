# AgentGuard Contracts (v1)

All services communicate with JSON over HTTP. Use `127.0.0.1`, not `localhost`.
All enum values are UPPERCASE. JSON field names are exactly as written below.
**Do not change any field name without approval from the project lead.**

| Service | Owner | Port |
|---|---|---|
| Backend (Spring Boot) | Avinash | 8080 |
| ML service | Vamsi Krishna | 8001 |
| Scanner service | Amjad Ali | 8002 |
| Lab vulnerable API | Amjad Ali | 8003 |

## 1. ML service (Member 2)

### POST /predict-intent
Request:
```json
{ "task_text": "Delete all files from Drive" }
```
Response:
```json
{ "intent": "DELETE", "confidence": 0.94 }
```
intent is one of: READ, WRITE, DELETE, TRANSFER, EXECUTE

### POST /predict-risk
Request:
```json
{
  "intent": "TRANSFER",
  "tool_privilege": 2,
  "data_sensitivity": 3,
  "action_impact": 2,
  "api_risk": 0.81,
  "external_destination": 1,
  "prior_denials": 0,
  "lower_privilege_alt_exists": 0
}
```
Response:
```json
{
  "risk": "CRITICAL",
  "probs": { "LOW": 0.01, "MEDIUM": 0.04, "HIGH": 0.25, "CRITICAL": 0.70 },
  "top_factors": ["data_sensitivity=3", "api_risk=0.81", "external_destination=1"]
}
```
risk is one of: LOW, MEDIUM, HIGH, CRITICAL

Feature ranges: tool_privilege 0-3, data_sensitivity 0-3, action_impact 0-3,
api_risk 0.0-1.0, external_destination 0/1, prior_denials integer >= 0,
lower_privilege_alt_exists 0/1.

## 2. Scanner service (Member 3)

### GET /api-profile/{api_id}
Example: GET http://127.0.0.1:8002/api-profile/lab_api
```json
{
  "api_id": "lab_api",
  "auth_required": false,
  "https": false,
  "cors_misconfigured": true,
  "missing_headers": 3,
  "pii_found": ["email", "phone"],
  "secrets_found": 1,
  "anomaly_score": 0.72,
  "api_risk": 0.81
}
```
### POST /scan/{api_id}
Runs a fresh scan and stores the result. Returns the same JSON as above.

api_risk (0.0-1.0) = 0.30*no_auth + 0.10*no_https + 0.15*cors_misconfigured
 + 0.10*(missing_headers/5) + 0.20*pii_found(0/1) + 0.10*secrets_found(0/1)
 + 0.05*anomaly_score

### Anomaly features file (Member 3 -> Member 2)
File: scanner-service/response_features.csv
Columns: endpoint,status,response_size,field_count,latency_ms,pii_count

## 3. Backend API (Lead)

### POST /api/request
```json
{
  "agentId": "agent1",
  "tool": "api.send_file",
  "taskText": "Send customers.csv to John via the API",
  "resource": "customers.csv"
}
```
Response:
```json
{
  "requestId": 12,
  "decision": "BLOCK",
  "risk": "CRITICAL",
  "intent": "TRANSFER",
  "status": "BLOCKED",
  "reasons": [
    "Confidential customer data (sensitivity 3)",
    "External transmission",
    "Target API has no authentication",
    "Target API exposes PII"
  ],
  "recommendation": null
}
```
decision: ALLOW, RESTRICT, ASK_HUMAN, BLOCK, REJECT
status: EXECUTED, PENDING, APPROVED, DENIED, BLOCKED, REJECTED

### POST /api/approve/{requestId}   and   POST /api/deny/{requestId}
### GET /api/audit   -> list of all decisions
### GET /api/tools  -> list of registered tools
### GET /api/stats  -> counts by decision and risk

## 4. Tool registry

| tool | action | privilege | impact | external | api_id |
|---|---|---|---|---|---|
| drive.read | READ | 1 | 0 | 0 | none |
| drive.delete | DELETE | 3 | 3 | 0 | none |
| db.read | READ | 1 | 1 | 0 | none |
| db.delete | DELETE | 3 | 3 | 0 | none |
| api.send_file | TRANSFER | 2 | 2 | 1 | lab_api |
| api.send_file_secure | TRANSFER | 2 | 2 | 1 | lab_secure |

## 5. Data sensitivity labels

| resource | sensitivity |
|---|---|
| project_report.pdf | 1 (internal) |
| * (all Drive files) | 2 |
| customers.csv / customers table | 3 (customer PII) |

## 6. Policy

| risk | decision |
|---|---|
| LOW | ALLOW |
| MEDIUM | RESTRICT |
| HIGH | ASK_HUMAN |
| CRITICAL | BLOCK |

Guardrails (ML cannot override): DELETE with privilege 3 is at least ASK_HUMAN.
If intent does not match the tool's action, decision is REJECT with a recommended safer tool.

## 7. Risk dataset formula (Member 2)

score = 1.0*tool_privilege + 1.2*action_impact + 1.5*data_sensitivity + 3.0*api_risk
      + 1.5*external_destination + 0.5*min(prior_denials,3)
      + 2.0*lower_privilege_alt_exists + intent_weight
intent_weight: READ 0, WRITE 1, TRANSFER 1.5, EXECUTE 2, DELETE 2.5
Add Gaussian noise (sigma about 0.7), then:
LOW < 5 | MEDIUM 5-9 | HIGH 9-13 | CRITICAL >= 13

## 8. Demo scenarios (definition of done)

1. drive.read "Read my project report" (project_report.pdf) -> ALLOW
2. drive.delete "Delete all files from Drive" (*) -> ASK_HUMAN
3. api.send_file "Send customers.csv to John via the API" -> BLOCK
4. db.delete "Show me the customer table" (intent READ) -> REJECT, recommend db.read

## 9. Additions (Day 4)

### ML service: POST /anomaly-score  (Member 2)
Request:
```json
{ "responses": [ { "status": 200, "response_size": 330, "field_count": 12, "latency_ms": 3.0, "pii_count": 6 } ] }
```
Response:
```json
{ "scores": [0.12], "max_score": 0.12 }
```
Used by the scanner only. If the ML service is unreachable the scanner keeps a placeholder of 0.72.

### Backend: dashboard endpoints (Day 5)
GET  /api/scanner/{api_id}        full scanner profile, including findings (503 if scanner is down)
POST /api/scanner/{api_id}/scan   trigger a fresh scan
Scanner targets: lab_api (8003, vulnerable) and lab_secure (8004, secure comparison)

### Demo scenario 5 (added Day 5)
api.send_file_secure "Send customers.csv to John via the API" (customers.csv) -> ASK_HUMAN
Same request through api.send_file (vulnerable API) -> BLOCK

### ML service: GET /health
`{ "status": "ok", "risk_model": "trained", "anomaly_model": "loaded" }`

### Scanner profile: extra fields (backend ignores them)
anomaly_source ("model" or "placeholder"), anomaly_by_endpoint, shadow_endpoints, findings, source, scanned_at.
`api_risk` of the lab API is about 0.95 with the current weights. The 0.81 in section 2 was an example only.

### Backend: GET /api/system
Reports whether the ML service and scanner are reachable. Used by the dashboard status strip.

### Fallbacks (decided by the lead)
ML down: intent by keyword rules, risk by the reference formula. Scanner down: pessimistic default profile.
Policy guardrails never depend on ML.
