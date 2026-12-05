"""Anomaly model: learns NORMAL response behaviour, scores how unusual a new response is.

Two parts, final score = the higher of the two:
  1. Isolation Forest: catches unusual COMBINATIONS inside the normal range.
  2. Range check: catches values far OUTSIDE anything seen in normal traffic
     (Isolation Forest cannot score beyond its training range).
"""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

BASE = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE / "artifacts" / "anomaly_model.pkl"


def _matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Model inputs. response_size is log-scaled so one huge response doesn't dominate.
    latency_ms is deliberately NOT used (local timing is noise)."""
    return pd.DataFrame({
        "status": df["status"].astype(float),
        "log_size": np.log1p(df["response_size"].astype(float)),
        "field_count": df["field_count"].astype(float),
        "pii_count": df["pii_count"].astype(float),
    })


def fit(df_normal: pd.DataFrame) -> dict:
    """Train on normal traffic only. Returns a dict (model + calibration numbers)."""
    X = _matrix(df_normal)
    iso = IsolationForest(n_estimators=300, random_state=42).fit(X)
    raw = -iso.score_samples(X)                 # higher = more unusual
    lo = float(np.median(raw))                  # typical normal
    span = max(float(raw.max()) - lo, 1e-3)     # how far the most unusual NORMAL row goes
    return {"iso": iso, "lo": lo, "span": span,
            "min": X.min().to_dict(), "max": X.max().to_dict()}


def range_score(bundle: dict, df: pd.DataFrame) -> np.ndarray:
    """0 inside the normal range. Grows as a value goes beyond the normal min/max,
    measured in units of the normal range width. Reaches 0.5 at half a width beyond, 1.0 at a full width."""
    X = _matrix(df)
    worst = np.zeros(len(X))
    for col in X.columns:
        lo, hi = bundle["min"][col], bundle["max"][col]
        width = max(hi - lo, 1.0)
        v = X[col].to_numpy()
        excess = np.maximum(np.maximum(lo - v, v - hi), 0.0) / width
        worst = np.maximum(worst, excess)
    return np.clip(worst, 0.0, 1.0)


def score(bundle: dict, df: pd.DataFrame) -> np.ndarray:
    raw = -bundle["iso"].score_samples(_matrix(df))
    iso_part = np.clip((raw - bundle["lo"]) / (2 * bundle["span"]), 0.0, 1.0)
    return np.round(np.maximum(iso_part, range_score(bundle, df)), 3)


def load():
    """Returns the saved bundle, or None if artifacts/anomaly_model.pkl does not exist yet."""
    return joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None