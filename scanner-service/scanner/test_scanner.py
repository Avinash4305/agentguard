"""End-to-end check of the scanner against the lab API.
Run (lab API must be running on 8003):  python -m scanner.test_scanner
"""
import json

from .profile import run_scan

LAB = "http://127.0.0.1:8003"
FAKE_SECRET = "sk_live_FAKEKEY0000000000000000"
REQUIRED_KEYS = {"api_id", "auth_required", "https", "cors_misconfigured",
                 "missing_headers", "pii_found", "secrets_found",
                 "anomaly_score", "api_risk"}


def run():
    p = run_scan("lab_api", LAB)

    # 1. The profile contains every field the backend needs
    missing = REQUIRED_KEYS - p.keys()
    assert not missing, f"missing keys: {missing}"

    # 2. Real findings
    assert p["source"] == "scan"
    assert p["auth_required"] is False
    assert p["https"] is False
    assert p["cors_misconfigured"] is True
    assert p["missing_headers"] == 3
    assert p["pii_found"] == ["email", "phone"], p["pii_found"]
    assert p["secrets_found"] == 1
    assert p["shadow_endpoints"] == ["/admin/config"]
    assert p["anomaly_source"] in ("model", "placeholder")

    # 3. The protected endpoint must NOT be flagged
    assert not any("/orders" in f for f in p["findings"]), "false positive on /orders"

    # 4. The secret value must never appear in the output
    assert FAKE_SECRET not in json.dumps(p), "SECRET LEAKED INTO PROFILE"

    # 5. Scores stay in range (exact 0.95 is not asserted, because Member 2's
    #    anomaly score will change it slightly)
    assert 0.0 <= p["anomaly_score"] <= 1.0
    assert 0.90 <= p["api_risk"] <= 1.0, p["api_risk"]

    print("All scanner tests passed")


if __name__ == "__main__":
    run()