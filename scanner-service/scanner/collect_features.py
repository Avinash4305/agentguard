"""Creates the training data for Member 2's anomaly model.

response_features.csv        = NORMAL behaviour of the documented lab endpoints
response_features_probe.csv  = responses from the hidden /admin/config endpoint
                               (unusual behaviour, used to TEST the anomaly model)

Run (lab API must be running):   python -m scanner.collect_features
"""
import csv
import random
import time
from pathlib import Path
from urllib.parse import urlparse

import httpx

from . import detectors

BASE_DIR = Path(__file__).resolve().parent.parent
LAB = "http://127.0.0.1:8003"
TOKEN = "Bearer lab-token-123"
COLUMNS = ["endpoint", "status", "response_size", "field_count", "latency_ms", "pii_count"]

random.seed(42)


def count_fields(obj) -> int:
    """Counts every key in a JSON structure (nested keys included)."""
    if isinstance(obj, dict):
        return sum(1 + count_fields(v) for v in obj.values())
    if isinstance(obj, list):
        return sum(count_fields(v) for v in obj)
    return 0


def measure(client, label, method, path, **kwargs) -> dict:
    start = time.perf_counter()
    r = client.request(method, LAB + path, **kwargs)
    latency = (time.perf_counter() - start) * 1000
    try:
        fields = count_fields(r.json())
    except ValueError:
        fields = 0
    pii = sum(detectors.scan_text(r.text)["pii"].values())
    return {"endpoint": label, "status": r.status_code, "response_size": len(r.content),
            "field_count": fields, "latency_ms": round(latency, 2), "pii_count": pii}


def write_csv(name, rows):
    path = BASE_DIR / name
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    print(f"Saved {len(rows)} rows -> {path.name}")


def main():
    if urlparse(LAB).hostname not in {"127.0.0.1", "localhost"}:
        raise SystemExit("Refusing to collect from a non-local target")

    normal, probe = [], []
    with httpx.Client(timeout=5.0) as c:
        for _ in range(30):
            normal.append(measure(c, "GET /users", "GET", "/users"))
        for _ in range(30):
            normal.append(measure(c, "GET /orders", "GET", "/orders", headers={"Authorization": TOKEN}))
        for _ in range(10):   # a protected endpoint saying "no" is normal behaviour too
            normal.append(measure(c, "GET /orders", "GET", "/orders"))
        for _ in range(30):
            body = {f"field{i}": "x" * random.randint(1, 20) for i in range(random.randint(1, 6))}
            normal.append(measure(c, "POST /upload", "POST", "/upload", json=body))
        for _ in range(15):
            probe.append(measure(c, "GET /admin/config", "GET", "/admin/config"))

    random.shuffle(normal)
    write_csv("response_features.csv", normal)
    write_csv("response_features_probe.csv", probe)


if __name__ == "__main__":
    main()
