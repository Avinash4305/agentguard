#!/bin/bash
ROOT="$(cd "$(dirname "$0")" && pwd)"
cleanup() { trap - SIGINT SIGTERM EXIT; echo "Stopping everything..."; kill 0; }
trap cleanup SIGINT SIGTERM EXIT

wait_for() {   # name, url, max seconds
  for i in $(seq 1 "${3:-30}"); do
    if curl -sf "$2" >/dev/null 2>&1; then echo "  OK: $1"; return 0; fi
    sleep 1
  done
  echo "  WARNING: $1 did not come up. Check its output above."; return 1
}

echo "1/5 Lab API, vulnerable (8003)"
(cd "$ROOT/scanner-service" && source venv/bin/activate && exec uvicorn labapi.main:app --port 8003) &
wait_for "lab API" http://127.0.0.1:8003/health

echo "2/5 Lab API, secure (8004)"
(cd "$ROOT/scanner-service" && source venv/bin/activate && exec uvicorn labapi.secure:app --port 8004) &
wait_for "secure API" http://127.0.0.1:8004/health

echo "3/5 ML service (8001)"
(cd "$ROOT/ml-service" && source venv/bin/activate && exec uvicorn app.main:app --port 8001) &
wait_for "ML service" http://127.0.0.1:8001/health

echo "4/5 Scanner (8002)"
(cd "$ROOT/scanner-service" && source venv/bin/activate && exec uvicorn scanner.main:app --port 8002) &
wait_for "scanner" http://127.0.0.1:8002/health
curl -s -X POST http://127.0.0.1:8002/scan/lab_api    >/dev/null && echo "  fresh scan: lab_api"
curl -s -X POST http://127.0.0.1:8002/scan/lab_secure >/dev/null && echo "  fresh scan: lab_secure"

echo "5/5 Backend (8080)"
if ls "$ROOT"/backend/target/*.jar >/dev/null 2>&1; then
  (cd "$ROOT/backend" && exec java -jar target/*.jar) &
else
  (cd "$ROOT/backend" && exec ./mvnw spring-boot:run -q) &
fi
wait_for "backend" http://127.0.0.1:8080/api/tools 120

echo ""
echo "READY: open http://127.0.0.1:8080   (Ctrl+C stops everything)"
wait
