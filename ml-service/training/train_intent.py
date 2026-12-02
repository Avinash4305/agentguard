from pathlib import Path
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

BASE = Path(__file__).resolve().parent.parent
df = pd.read_csv(BASE / "data" / "intent.csv")

X_train, X_test, y_train, y_test = train_test_split(
    df["text"], df["label"], test_size=0.2, random_state=42, stratify=df["label"])

pipe = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1, 2), lowercase=True)),
    ("clf", LogisticRegression(max_iter=1000)),
])
pipe.fit(X_train, y_train)

print("=== Held-out test (20% of generated data) ===")
print("Accuracy:", round(accuracy_score(y_test, pipe.predict(X_test)), 3))
print(classification_report(y_test, pipe.predict(X_test)))

manual = BASE / "data" / "intent_test_manual.csv"
if manual.exists():
    m = pd.read_csv(manual)
    pred = pipe.predict(m["text"])
    print("=== Manual test set (the honest one) ===")
    print("Accuracy:", round(accuracy_score(m["label"], pred), 3))
    for t, l, p in zip(m["text"], m["label"], pred):
        if l != p:
            print(f"  WRONG: '{t}' expected {l}, got {p}")

# Final model: train on ALL data, then save
pipe.fit(df["text"], df["label"])
(BASE / "artifacts").mkdir(exist_ok=True)
joblib.dump(pipe, BASE / "artifacts" / "intent_model.pkl")
print("Saved artifacts/intent_model.pkl")