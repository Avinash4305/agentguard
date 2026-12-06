# AgentGuard ML Models: Model Card

## Models
| Model | Type | Input | Output | File |
|---|---|---|---|---|
| Intent | TF-IDF + Logistic Regression | one sentence | READ/WRITE/DELETE/TRANSFER/EXECUTE + confidence | artifacts/intent_model.pkl |
| Risk | Gradient Boosting (one-hot intent + 7 numbers) | 8 features | LOW/MEDIUM/HIGH/CRITICAL + probabilities + top factors | artifacts/risk_model.pkl |
| Anomaly | Isolation Forest + range check | status, log size, field count, PII count | score 0 to 1 | artifacts/anomaly_model.pkl |

## Training data
- Intent: 576 sentences, generated from templates plus about 75 hand-written. Synthetic and small.
- Risk: 5,000 rows generated from a documented scoring formula plus Gaussian noise (sigma 0.7).
  The labels are therefore synthetic and reproduce our own policy.
- Anomaly: 100 responses from the intentionally vulnerable lab API (normal traffic only).

## Results (held-out or unseen data)
- Intent: manual set 93.3% (30 sentences), hard set 93.5% (31 sentences), test-agent sentences 10/10
- Risk: accuracy 85.1%, unsafe cases missed 4.3%, vs simple rules 51.7% accuracy and 21.6% missed, vs formula (teacher) 87.6% accuracy and 3.7% missed
- Anomaly: normal flagged 0%, /admin/config flagged 0%, AUC 0.600. Extreme synthetic cases: 3 of 4 at 1.000, server error 0.493

## Intended use
A classroom prototype showing risk-based control of AI-agent tool calls.

## Known limitations
- Labels are synthetic, so the risk model cannot be better than the formula that made them.
- Intent uses bag-of-words and does not understand negation. Indirect wording for EXECUTE ("bring the service up") was misread as READ.
- The anomaly model learned from one tiny API, and a small hidden endpoint may look normal to it. Isolation Forest alone could not score values beyond its training range, so a range check was added.
- Not evaluated on real agent traffic. Not for production use.

## Safeguards outside the models
The Spring Boot backend has hard guardrails (a high-privilege DELETE always needs human approval,
an intent/tool mismatch is rejected) and rule-based fallbacks if this service is down.