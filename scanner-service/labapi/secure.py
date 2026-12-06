"""AgentGuard SECURE comparison API (port 8004), the well-built twin of the vulnerable lab API.
Run only on 127.0.0.1. Used to show that the scanner does NOT flag everything.

Controls in place:
  - every data endpoint needs a token
  - all 5 security headers set
  - CORS limited to one named origin
  - only GET/POST allowed
  - no hidden endpoints, no PII or secrets in any response
Deliberately NOT fixed: plain HTTP (local HTTPS needs certificates), so the scanner should report
exactly one finding for this API.
"""
from typing import Optional

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="AgentGuard Lab API (SECURE comparison)", version="1.0")

app.add_middleware(CORSMiddleware, allow_origins=["https://app.example"],
                   allow_methods=["GET", "POST"], allow_headers=["Authorization", "Content-Type"])

VALID_TOKEN = "secure-token-456"


DOCS_PATHS = {"/docs", "/redoc", "/docs/oauth2-redirect"}
DOCS_CSP = ("default-src 'none'; "
            "script-src 'unsafe-inline' https://cdn.jsdelivr.net; "
            "style-src 'unsafe-inline' https://cdn.jsdelivr.net; "
            "img-src data: https://fastapi.tiangolo.com https://cdn.jsdelivr.net; "
            "connect-src 'self'")


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    if request.url.path in DOCS_PATHS:
        response.headers["Content-Security-Policy"] = DOCS_CSP
    else:
        response.headers["Content-Security-Policy"] = "default-src 'none'"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response

def require_token(authorization: Optional[str]):
    if authorization != f"Bearer {VALID_TOKEN}":
        raise HTTPException(status_code=401, detail="Missing or invalid token")


@app.get("/")
def root():
    return {"service": "lab_secure"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/users")
def users(authorization: Optional[str] = Header(default=None)):
    require_token(authorization)
    return [{"id": 1, "name": "Demo User"}]


@app.get("/orders")
def orders(authorization: Optional[str] = Header(default=None)):
    require_token(authorization)
    return [{"order_id": "B200", "item": "Keyboard", "amount": 3000}]


@app.post("/upload")
def upload(payload: dict, authorization: Optional[str] = Header(default=None)):
    require_token(authorization)
    return {"received_fields": len(payload), "status": "stored"}
