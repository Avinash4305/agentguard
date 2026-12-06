import json
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlparse

import httpx
from fastapi import FastAPI, HTTPException

from .profile import run_scan, stub_profile

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"

TARGETS = {"lab_api": "http://127.0.0.1:8003", "lab_secure": "http://127.0.0.1:8004"}
ALLOWED_HOSTS = {"127.0.0.1", "localhost"}      # safety: we only ever scan our own machine
PROFILES: dict = {}


def do_scan(api_id: str) -> dict:
    base = TARGETS[api_id]
    if urlparse(base).hostname not in ALLOWED_HOSTS:
        raise ValueError("Refusing to scan a non-local target")
    profile = run_scan(api_id, base)
    PROFILES[api_id] = profile
    DATA.mkdir(exist_ok=True)
    (DATA / f"profile_{api_id}.json").write_text(json.dumps(profile, indent=2))
    return profile


@asynccontextmanager
async def lifespan(app: FastAPI):
    for api_id in TARGETS:                       # scan once at startup if the lab API is up
        try:
            do_scan(api_id)
            print(f"[scanner] initial scan of {api_id} done")
        except Exception as e:
            print(f"[scanner] could not scan {api_id} at startup: {e}")
    yield


app = FastAPI(title="AgentGuard Scanner Service", lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api-profile/{api_id}")
def get_profile(api_id: str):
    if api_id not in TARGETS:
        raise HTTPException(status_code=404, detail="Unknown api_id")
    if api_id in PROFILES:
        return PROFILES[api_id]
    saved = DATA / f"profile_{api_id}.json"
    if saved.exists():
        return json.loads(saved.read_text())
    return stub_profile(api_id)                  # never fail the backend


@app.post("/scan/{api_id}")
def scan(api_id: str):
    if api_id not in TARGETS:
        raise HTTPException(status_code=404, detail="Unknown api_id")
    try:
        return do_scan(api_id)
    except (httpx.HTTPError, OSError):
        raise HTTPException(status_code=503, detail="Target API is not reachable. Is it running?")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
