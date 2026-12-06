"""Checks the scanner's JSON against docs/CONTRACTS.md. Scanner must be running on 8002.
  python -m scanner.test_contract
"""
import json
import sys

import httpx

SCANNER = "http://127.0.0.1:8002"
failures = 0


def check(name, condition):
    global failures
    print(("PASS  " if condition else "FAIL  ") + name)
    failures += 0 if condition else 1


def is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def validate(api_id):
    r = httpx.post(f"{SCANNER}/scan/{api_id}", timeout=30.0)
    check(f"{api_id}: POST /scan returns 200", r.status_code == 200)
    r = httpx.get(f"{SCANNER}/api-profile/{api_id}", timeout=5.0)
    check(f"{api_id}: GET /api-profile returns 200", r.status_code == 200)
    p = r.json()
    check(f"{api_id}: api_id matches", p.get("api_id") == api_id)
    for k in ("auth_required", "https", "cors_misconfigured"):
        check(f"{api_id}: {k} is a boolean", isinstance(p.get(k), bool))
    check(f"{api_id}: missing_headers is an int 0-5", is_int(p.get("missing_headers")) and 0 <= p["missing_headers"] <= 5)
    check(f"{api_id}: secrets_found is an int >= 0", is_int(p.get("secrets_found")) and p["secrets_found"] >= 0)
    check(f"{api_id}: pii_found is a list of strings",
          isinstance(p.get("pii_found"), list) and all(isinstance(x, str) for x in p["pii_found"]))
    check(f"{api_id}: anomaly_score is a number 0-1", is_num(p.get("anomaly_score")) and 0 <= p["anomaly_score"] <= 1)
    check(f"{api_id}: api_risk is a number 0-1", is_num(p.get("api_risk")) and 0 <= p["api_risk"] <= 1)
    check(f"{api_id}: no secret values in the JSON", "FAKEKEY" not in json.dumps(p))


def main():
    try:
        check("GET /health", httpx.get(f"{SCANNER}/health", timeout=5.0).status_code == 200)
        validate("lab_api")
        validate("lab_secure")
        check("unknown api_id gives 404", httpx.get(f"{SCANNER}/api-profile/nope", timeout=5.0).status_code == 404)
    except (httpx.HTTPError, OSError) as e:
        sys.exit(f"Scanner not reachable on 8002 ({e}). Start it first, with both lab APIs running.")
    print(f"\n{'ALL PASSED' if failures == 0 else str(failures) + ' FAILED'}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
