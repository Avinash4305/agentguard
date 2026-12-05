"""Calls the ML service's /anomaly-score endpoint. Never raises: returns None on any problem."""
import httpx

ML_URL = "http://127.0.0.1:8001"          # local only, same safety rule as the rest of the scanner
KEYS = ("status", "response_size", "field_count", "latency_ms", "pii_count")


def anomaly_scores(rows):
    """rows: list of feature dicts. Returns (list_of_scores, max_score) or None."""
    if not rows:
        return None
    payload = {"responses": [{k: row[k] for k in KEYS} for row in rows]}
    try:
        r = httpx.post(f"{ML_URL}/anomaly-score", json=payload, timeout=3.0)
        r.raise_for_status()
        data = r.json()
        scores = [float(s) for s in data["scores"]]
        top = float(data["max_score"])
        if len(scores) != len(rows) or not 0.0 <= top <= 1.0:
            return None                      # answer does not match the contract, don't trust it
        return scores, top
    except Exception:
        return None