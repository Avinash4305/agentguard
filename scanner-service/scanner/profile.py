from datetime import datetime, timezone

import httpx

from . import checks, detectors

# DAY 4: replaced by Member 2's anomaly model.
PLACEHOLDER_ANOMALY = 0.72


def compute_api_risk(no_auth, no_https, cors, missing_headers, pii, secrets, anomaly) -> float:
    r = (0.30 * no_auth + 0.10 * no_https + 0.15 * cors
         + 0.10 * (missing_headers / 5) + 0.20 * pii + 0.10 * secrets + 0.05 * anomaly)
    return round(min(1.0, r), 2)


def run_scan(api_id: str, base_url: str) -> dict:
    with httpx.Client(timeout=5.0, follow_redirects=False) as client:
        spec = checks.fetch_spec(client, base_url)
        endpoints = checks.list_endpoints(spec)
        auth = checks.check_auth(client, base_url, endpoints)
        https = checks.check_https(base_url)
        missing = checks.check_headers(client, base_url)
        cors, cors_value = checks.check_cors(client, base_url)
        bad_methods = checks.check_methods(client, base_url, endpoints)
        shadow = checks.discover_shadow(client, base_url, endpoints)

    open_eps = [a["endpoint"] for a in auth if a["open"]]
    findings = []

    # --- PII and secrets: scan everything reachable without credentials ---
    bodies = [(a["endpoint"], a["body"]) for a in auth if a["open"]]
    bodies += [(f"GET {s['path']}", s["body"]) for s in shadow]

    pii_types, secrets = set(), {}
    for name, body in bodies:
        res = detectors.scan_text(body)
        for kind, n in res["pii"].items():
            pii_types.add(kind)
            findings.append(f"PII ({kind}, {n} found) exposed without authentication: {name}")
        for value, kind in res["secrets"].items():
            secrets[value] = kind
            findings.append(f"Secret ({kind}) exposed without authentication: {name}")

    # --- other findings ---
    for ep in open_eps:
        findings.append(f"No authentication required: {ep}")
    for s in shadow:
        findings.append(f"Undocumented (shadow) endpoint reachable: GET {s['path']}")
    if not https:
        findings.append("API served over plain HTTP")
    if cors:
        findings.append(f"CORS allows untrusted origin (Access-Control-Allow-Origin: {cors_value})")
    if missing:
        findings.append(f"Missing security headers: {', '.join(missing)}")
    findings += [f"Risky method accepted: {m}" for m in bad_methods]

    pii_list = sorted(pii_types)
    anomaly = PLACEHOLDER_ANOMALY

    return {
        "api_id": api_id,
        "auth_required": len(open_eps) == 0,
        "https": https,
        "cors_misconfigured": cors,
        "missing_headers": len(missing),
        "pii_found": pii_list,
        "secrets_found": len(secrets),
        "anomaly_score": anomaly,
        "api_risk": compute_api_risk(
            no_auth=1 if open_eps else 0, no_https=0 if https else 1,
            cors=1 if cors else 0, missing_headers=len(missing),
            pii=1 if pii_list else 0, secrets=1 if secrets else 0, anomaly=anomaly),
        # Extra fields. The backend ignores unknown fields, so these are safe.
        "source": "scan",
        "scanned_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "shadow_endpoints": [s["path"] for s in shadow],
        "findings": findings,
    }


def stub_profile(api_id: str) -> dict:
    """Fixed profile from CONTRACTS.md, used only if no scan is possible."""
    return {
        "api_id": api_id, "auth_required": False, "https": False,
        "cors_misconfigured": True, "missing_headers": 3,
        "pii_found": ["email", "phone"], "secrets_found": 1,
        "anomaly_score": 0.72, "api_risk": 0.81,
        "source": "stub", "findings": ["Stub profile: no real scan available"],
    }