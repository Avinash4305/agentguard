from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

from app import anomaly

BASE = Path(__file__).resolve().parent.parent
(BASE / "reports").mkdir(exist_ok=True)
(BASE / "artifacts").mkdir(exist_ok=True)

normal = pd.read_csv(BASE / "data" / "response_features.csv")
probe = pd.read_csv(BASE / "data" / "response_features_probe.csv")
print(f"normal rows: {len(normal)}   probe rows (/admin/config): {len(probe)}")

# Hand-made EXTREME cases (synthetic, labelled as such in the report)
extremes = pd.DataFrame([
    ("EXTREME mass data leak", 200, 48000, 900, 40.0, 300),
    ("EXTREME server error",   500, 120,   1,   10.0, 0),
    ("EXTREME empty 200",      200, 2,     0,   5.0,  0),
    ("EXTREME card dump",      200, 5200,  60,  12.0, 40),
], columns=["endpoint", "status", "response_size", "field_count", "latency_ms", "pii_count"])

# ---- honest evaluation: train on 80% of normal, test on the unseen 20% + the probe
tr, te = train_test_split(normal, test_size=0.2, random_state=42)
bundle = anomaly.fit(tr)
s_norm = anomaly.score(bundle, te)
s_probe = anomaly.score(bundle, probe)
s_ext = anomaly.score(bundle, extremes)

auc = roc_auc_score([0] * len(s_norm) + [1] * len(s_probe), list(s_norm) + list(s_probe))
print(f"\nHeld-out NORMAL : mean score {s_norm.mean():.3f}, flagged (>0.5): {(s_norm > 0.5).mean():.0%}  <- false alarms")
print(f"/admin/config   : mean score {s_probe.mean():.3f}, flagged (>0.5): {(s_probe > 0.5).mean():.0%}  <- detections")
print(f"AUC (normal vs /admin/config): {auc:.3f}")
print("\nExtreme synthetic cases:")
for name, sc in zip(extremes["endpoint"], s_ext):
    print(f"  {name:<26} {sc:.3f}")

plt.figure(figsize=(7, 4))
plt.hist(s_norm, bins=20, range=(0, 1), alpha=0.6, label="normal (held out)")
plt.hist(s_probe, bins=20, range=(0, 1), alpha=0.6, label="/admin/config")
plt.hist(s_ext, bins=20, range=(0, 1), alpha=0.6, label="extreme (synthetic)")
plt.axvline(0.5, color="grey", linestyle="--")
plt.xlabel("anomaly score"); plt.ylabel("responses"); plt.legend(); plt.title("Anomaly scores")
plt.tight_layout()
plt.savefig(BASE / "reports" / "anomaly_scores.png", dpi=150)

# ---- final model: train on ALL normal rows and save
final = anomaly.fit(normal)
joblib.dump(final, anomaly.MODEL_PATH)
print("\nSaved", anomaly.MODEL_PATH.name)