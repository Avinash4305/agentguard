"""
AgentGuard LAB API - INTENTIONALLY VULNERABLE.
Run only on 127.0.0.1 for demos. Never expose to a network or the internet.

Planted flaws:
  1. GET /users         -> no authentication, leaks emails and phone numbers
  2. GET /orders        -> requires a token (the correctly secured endpoint)
  3. GET /admin/config  -> hidden from the OpenAPI spec, leaks a (fake) API key
  4. POST /upload       -> no authentication, no validation
  5. Plain HTTP, CORS allows every origin, only 2 of 5 security headers set
"""
from typing import Optional

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="AgentGuard Lab API (INTENTIONALLY VULNERABLE)", version="1.0")

# FLAW: any website may call this API from a browser
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

VALID_TOKEN = "lab-token-123"

USERS = [
    {"id": 1, "name": "Asha Rao", "email": "asha.rao@example.com", "phone": "+91-9876543210"},
    {"id": 2, "name": "Ravi Kumar", "email": "ravi.kumar@example.com", "phone": "+91-9123456780"},
    {"id": 3, "name": "John Mathew", "email": "john.mathew@example.com", "phone": "+91-9988776655"},
]

ORDERS = [
    {"order_id": "A100", "item": "Laptop", "amount": 55000},
    {"order_id": "A101", "item": "Monitor", "amount": 12000},
]


@app.middleware("http")
async def some_security_headers(request: Request, call_next):
    response = await call_next(request)
    # Only 2 of the 5 important headers are set. The other 3 are deliberately missing.
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


@app.get("/")
def root():
    return {"service": "lab_api", "warning": "intentionally vulnerable, demo only"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/users")
def users():
    # FLAW: no auth check, and the response leaks personal data
    return USERS


@app.get("/orders")
def orders(authorization: Optional[str] = Header(default=None)):
    # Correct behaviour: reject requests without a valid token
    if authorization != f"Bearer {VALID_TOKEN}":
        raise HTTPException(status_code=401, detail="Missing or invalid token")
    return ORDERS


@app.get("/admin/config", include_in_schema=False)   # FLAW: hidden "shadow" endpoint
def admin_config():
    # FLAW: no auth, leaks a (fake) secret
    return {"env": "production", "db_user": "admin",
            "api_key": "sk_live_FAKEKEY0000000000000000"}


@app.post("/upload")
def upload(payload: dict):
    # FLAW: no authentication, no validation of what is uploaded
    return {"received_fields": len(payload), "status": "stored"}
