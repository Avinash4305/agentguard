from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")                      # draw to files, no pop-up windows
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import cross_val_score, train_test_split

from app.risk_model import FEATURES, LEVELS, MODEL_PATH, build_pipeline

BASE = Path(__file__).resolve().parent.parent
(BASE / "reports").mkdir(exist_ok=True)
(BASE / "artifacts").mkdir(exist_ok=True)

df = pd.read_csv(BASE / "data" / "risk.csv")
assert "score" not in FEATURES
print("Class balance:\n", df["risk"].value_counts(normalize=True).round(3), "\n")

X, y = df[FEATURES], df["risk"]
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

pipe = build_pipeline("gb")
cv = cross_val_score(build_pipeline("gb"), X_tr, y_tr, cv=5, scoring="accuracy")
print(f"5-fold CV accuracy on training part: {cv.mean():.3f} (+/- {cv.std():.3f})")

pipe.fit(X_tr, y_tr)
pred = pipe.predict(X_te)
print(f"Held-out test accuracy: {accuracy_score(y_te, pred):.3f}")
print(classification_report(y_te, pred, labels=LEVELS, digits=3))

# Feature importance chart (goes into the report)
names = [n.split("__")[-1] for n in pipe.named_steps["prep"].get_feature_names_out()]
imp = pd.Series(pipe.named_steps["clf"].feature_importances_, index=names).sort_values()
imp.plot.barh(figsize=(7, 4), title="Risk model: feature importance")
plt.tight_layout()
plt.savefig(BASE / "reports" / "feature_importance.png", dpi=150)

# Final model: retrain on ALL data and save
final = build_pipeline("gb").fit(X, y)
joblib.dump(final, MODEL_PATH)
print("Saved", MODEL_PATH.name)