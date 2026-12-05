"""Individual security checks. Each one tests a single thing and returns plain data."""
import httpx
from . import features

REQUIRED_HEADERS = [
    "x-content-type-options",
    "x-frame-options",
    "strict-transport-security",
    "content-security-policy",
    "referrer-policy",
]
SKIP_PATHS = {"/", "/health", "/docs", "/redoc", "/openapi.json"}
EVIL_ORIGIN = "https://evil.example"
SAFE_STATUS = {401, 403, 404, 405, 501}   # a "no" answer to a risky method

# Paths commonly left behind by developers. We only look for them on OUR lab API.
COMMON_PATHS = [
    "/admin", "/admin/config", "/config", "/debug", "/.env", "/backup",
    "/internal", "/metrics", "/actuator", "/server-status", "/console",
    "/graphql", "/swagger.json", "/api/v1/users", "/users/all",
]


def fetch_spec(client: httpx.Client, base: str) -> dict:
    r = client.get(f"{base}/openapi.json")
    r.raise_for_status()
    return r.json()


def list_endpoints(spec: dict):
    """Documented endpoints as (path, METHOD). Skips docs pages and {param} paths."""
    found = []
    for path, ops in spec.get("paths", {}).items():
        if "{" in path or path in SKIP_PATHS:
            continue
        for method in ops:
            if method.upper() in ("GET", "POST", "PUT", "PATCH", "DELETE"):
                found.append((path, method.upper()))
    return found


def check_auth(client: httpx.Client, base: str, endpoints):
    """Call every GET/POST endpoint WITHOUT a token. Status 200 = open to everyone.
    The body of open endpoints is kept, because that is exactly what an attacker would see.
    The feature row of every response (open or not) is kept for the anomaly model."""
    results = []
    for path, method in endpoints:
        if method == "GET":
            r = client.get(base + path)
        elif method == "POST":
            r = client.post(base + path, json={})
        else:
            continue
        is_open = r.status_code == 200
        results.append({"endpoint": f"{method} {path}", "status": r.status_code,
                        "open": is_open, "body": r.text if is_open else "",
                        "features": features.describe(r)})
    return results


def check_https(base: str) -> bool:
    return base.lower().startswith("https://")


def check_headers(client: httpx.Client, base: str):
    """Return the list of required security headers that are MISSING."""
    r = client.get(base + "/")
    return [h for h in REQUIRED_HEADERS if h not in r.headers]


def check_cors(client: httpx.Client, base: str):
    """Pretend to be a request from an evil website. Is it allowed?"""
    r = client.get(base + "/", headers={"Origin": EVIL_ORIGIN})
    allow = r.headers.get("access-control-allow-origin")
    return allow in ("*", EVIL_ORIGIN), allow


def check_methods(client: httpx.Client, base: str, endpoints):
    """Try PUT and DELETE on documented GET endpoints. Anything but a 'no' is a finding."""
    flagged = []
    for path, method in endpoints:
        if method != "GET":
            continue
        for bad in ("PUT", "DELETE"):
            r = client.request(bad, base + path)
            if r.status_code not in SAFE_STATUS:
                flagged.append(f"{bad} {path} answered {r.status_code}")
    return flagged


def discover_shadow(client: httpx.Client, base: str, endpoints):
    """Shadow endpoints = reachable paths that are NOT in the OpenAPI spec.
    Returns a list of {"path", "status", "body", "features"}."""
    documented = {p for p, _ in endpoints} | SKIP_PATHS

    # Soft-404 guard: if a made-up path answers 200, the server says "yes" to everything
    # and probing would produce false alarms, so we skip.
    if client.get(base + "/zz-not-a-real-path-9x7").status_code == 200:
        return []

    found = []
    for path in COMMON_PATHS:
        if path in documented:
            continue
        r = client.get(base + path)
        if r.status_code == 200:
            found.append({"path": path, "status": r.status_code, "body": r.text,
                          "features": features.describe(r)})
    return found
