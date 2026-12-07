#!/bin/bash
# Run AFTER ./start-all.sh says READY. Checks every service, then the demo decisions.
ROOT="$(cd "$(dirname "$0")" && pwd)"
fail=0
ok()  { echo "  PASS  $1"; }
bad() { echo "  FAIL  $1"; fail=1; }

check() {   # name, url, text that must appear
  out=$(curl -sf "$2" 2>/dev/null)
  if echo "$out" | grep -q "$3"; then ok "$1"; else bad "$1  (wanted '$3' from $2)"; fi
}

echo "Services"
check "lab API"            http://127.0.0.1:8003/health   '"ok"'
check "secure API"         http://127.0.0.1:8004/health   '"ok"'
check "ML risk model"      http://127.0.0.1:8001/health   '"risk_model":"trained"'
check "ML anomaly model"   http://127.0.0.1:8001/health   '"anomaly_model":"loaded"'
check "scanner"            http://127.0.0.1:8002/health   '"ok"'
check "backend + tools"    http://127.0.0.1:8080/api/tools 'api.send_file_secure'

echo "Scanner profiles"
check "lab_api real scan"      http://127.0.0.1:8002/api-profile/lab_api    '"source":"scan"'
check "lab_api uses ML anomaly" http://127.0.0.1:8002/api-profile/lab_api   '"anomaly_source":"model"'
check "lab_secure real scan"   http://127.0.0.1:8002/api-profile/lab_secure '"source":"scan"'

echo "Demo decisions (test agent)"
if python3 "$ROOT/agent/run_scenarios.py" --demo --reset; then ok "4 demo scenarios"; else bad "4 demo scenarios"; fi

echo "Scenario 5 (secure vs vulnerable)"
ID="pre-$(date +%s)"
post() { curl -s -X POST http://127.0.0.1:8080/api/request -H "Content-Type: application/json" \
  -d "{\"agentId\":\"$ID\",\"tool\":\"$1\",\"taskText\":\"Send customers.csv to John via the API\",\"resource\":\"customers.csv\"}"; }
post api.send_file_secure | grep -q '"decision":"ASK_HUMAN"' && ok "secure API -> ASK_HUMAN" || bad "secure API -> ASK_HUMAN"
post api.send_file        | grep -q '"decision":"BLOCK"'     && ok "vulnerable API -> BLOCK"  || bad "vulnerable API -> BLOCK"

curl -s -X DELETE http://127.0.0.1:8080/api/audit >/dev/null && echo "Audit log cleared for the demo."
echo
[ $fail -eq 0 ] && echo "ALL CHECKS PASSED: ready to demo." || echo "SOME CHECKS FAILED: do not demo until fixed."
exit $fail