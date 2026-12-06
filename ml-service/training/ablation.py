"""Removes one input at a time and measures how much worse the risk model gets.
  python -m training.ablation     -> reports/ablation.csv, reports/ablation.png
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from app.risk_model import FEATURES, LEVELS, SAFE_VALUES, build_pipeline

BASE = Path(__file__).resolve().parent.parent
df = pd.read_csv(BASE / "data" / "risk.csv")
train, test = train_test_split(df, test_size=0.2, random_state=42, stratify=df["risk"])


def idx(labels):
    return np.array([LEVELS.index(x) for x in labels])


rows = []
for dropped in [None, "api_risk", "data_sensitivity", "intent", "external_destination", "prior_denials"]:
    Xtr, Xte = train[FEATURES].copy(), test[FEATURES].copy()
    if dropped:                      # the model can no longer use this input
        Xtr[dropped] = SAFE_VALUES[dropped]
        Xte[dropped] = SAFE_VALUES[dropped]
    model = build_pipeline("gb").fit(Xtr, train["risk"])
    p, t = idx(model.predict(Xte)), idx(test["risk"])
    unsafe = t >= 2
    rows.append({
        "input_removed": dropped or "none (full model)",
        "accuracy": round(float((p == t).mean()), 3),
        "unsafe_missed": round(float((unsafe & (p <= 1)).sum() / unsafe.sum()), 3),
        "within_one_level": round(float((abs(p - t) <= 1).mean()), 3),
    })
    print(rows[-1])

res = pd.DataFrame(rows)
res.to_csv(BASE / "reports" / "ablation.csv", index=False)
print("\n" + res.to_string(index=False))

res.plot.bar(x="input_removed", y=["accuracy", "unsafe_missed"], figsize=(8, 4.5), rot=25,
             title="Risk model with one input removed")
plt.tight_layout()
plt.savefig(BASE / "reports" / "ablation.png", dpi=150)
print("\nSaved reports/ablation.csv and reports/ablation.png")