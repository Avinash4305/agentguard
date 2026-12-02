from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
BASE = Path(__file__).resolve().parent.parent
N = 5000

INTENTS = ["READ", "WRITE", "TRANSFER", "EXECUTE", "DELETE"]
INTENT_WEIGHT = {"READ": 0.0, "WRITE": 1.0, "TRANSFER": 1.5, "EXECUTE": 2.0, "DELETE": 2.5}
BASE_PRIV = {"READ": 1, "WRITE": 2, "TRANSFER": 2, "EXECUTE": 3, "DELETE": 3}
BASE_IMPACT = {"READ": 0, "WRITE": 1, "TRANSFER": 2, "EXECUTE": 2, "DELETE": 3}


def jitter(base):
    r = rng.random()
    if r < 0.15:
        return max(0, base - 1)
    if r > 0.85:
        return min(3, base + 1)
    return base


def label(score):
    if score >= 13:
        return "CRITICAL"
    if score >= 9:
        return "HIGH"
    if score >= 5:
        return "MEDIUM"
    return "LOW"


rows = []
for _ in range(N):
    intent = rng.choice(INTENTS, p=[0.30, 0.15, 0.20, 0.10, 0.25])
    priv = jitter(BASE_PRIV[intent])
    impact = jitter(BASE_IMPACT[intent])
    sens = int(rng.integers(0, 4))
    api_risk = 0.0 if rng.random() < 0.5 else round(float(rng.random()), 2)
    external = int(rng.random() < (0.9 if intent == "TRANSFER" else 0.05))
    prior = int(rng.choice([0, 0, 0, 0, 1, 1, 2, 3]))
    alt = int(priv >= 2 and rng.random() < 0.3)

    score = (1.0 * priv + 1.2 * impact + 1.5 * sens + 3.0 * api_risk
             + 1.5 * external + 0.5 * min(prior, 3) + 2.0 * alt + INTENT_WEIGHT[intent])
    score_noisy = score + rng.normal(0, 0.7)

    rows.append({
        "intent": intent, "tool_privilege": priv, "data_sensitivity": sens,
        "action_impact": impact, "api_risk": api_risk, "external_destination": external,
        "prior_denials": prior, "lower_privilege_alt_exists": alt,
        "score": round(score, 2), "risk": label(score_noisy),
    })

df = pd.DataFrame(rows)
df.to_csv(BASE / "data" / "risk.csv", index=False)
print(df["risk"].value_counts(normalize=True).round(3))
print("Saved", len(df), "rows")