"""Turns an HTTP response into the feature row used by the anomaly model.

Must stay consistent with scanner/collect_features.py (same fields, same counting rules),
otherwise the model would be scoring numbers it was never trained on.
"""
from . import detectors


def count_fields(obj) -> int:
    """Counts every key in a JSON structure (nested keys included)."""
    if isinstance(obj, dict):
        return sum(1 + count_fields(v) for v in obj.values())
    if isinstance(obj, list):
        return sum(count_fields(v) for v in obj)
    return 0


def describe(r) -> dict:
    """Feature row for one httpx response."""
    try:
        latency = round(r.elapsed.total_seconds() * 1000, 2)
    except RuntimeError:                    # elapsed is only available on a finished request
        latency = 0.0
    try:
        fields = count_fields(r.json())
    except ValueError:
        fields = 0
    pii = sum(detectors.scan_text(r.text)["pii"].values())
    return {
        "status": r.status_code,
        "response_size": len(r.content),
        "field_count": fields,
        "latency_ms": latency,
        "pii_count": pii,
    }