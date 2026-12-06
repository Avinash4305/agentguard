# AgentGuard Report Outline

Owner key: LEAD = backend/dashboard, M2 = ML, M3 = scanner/docs

## 1. Abstract (M3, last, 150 words)
## 2. Introduction (M3)
- Problem: AI agents call tools and APIs and may do dangerous things
- Why least privilege and risk-based control matter
- Objectives (4 to 5 bullets)
## 3. Related Work (M3, 1 page)
- AI agent authorization and least privilege (cite carefully, only sources actually read)
- API security and OWASP API Security Top 10
- What is different here: one enforcement layer combining agent intent, data sensitivity and API risk
## 4. System Architecture (LEAD)
- architecture.png, component table, one request flow, ports and contracts
## 5. Module Descriptions
### 5.1 Backend: interceptor, tool registry, policy engine, guardrails, audit log (LEAD)
### 5.2 ML service (M2)
- Intent classifier: data, TF-IDF + Logistic Regression, results
- Risk model: synthetic data and formula, Gradient Boosting, explanations (occlusion)
- Anomaly model: Isolation Forest, calibration
### 5.3 API scanner (M3)
| Metric | Vulnerable API | Secure API |
|---|---|---|
| Authentication required | False| True |
| HTTPS | False | False |
| CORS misconfigured | True | False |
| Missing headers | 3 | 0 |
| PII detected | ['email', 'phone'] | [] |
| Secrets detected | 1 | 0 |
| Shadow endpoints | ['/admin/config'] | [] |
| Anomaly score | 0.5 | 0.5 |
| API risk score | 0.94 | 0.12 |

The formula as follows
api_risk = 0.30*no_auth + 0.10*no_https + 0.15*cors + 0.10*(missing_headers/5) + 0.20*pii + 0.10*secrets + 0.05*anomaly.

| Detector | Precision | Recall |
|---|---|---|
| Email | 1.00 | 0.75 |
| Phone | 0.80 | 0.80 |
| Card | 1.00 | 1.00 |
| Secret | 1.00 | 0.86 |
## 6. Implementation Details (all)
- Technologies, repo structure, Mac/Windows setup, Git workflow
## 7. Results and Evaluation
- Intent accuracy (M2), risk model vs baselines (M2), anomaly results (M2)
- Scanner findings table on the lab API (M3)
- Test-case table from agent/test_results.md (M2)
- 4 demo scenarios with screenshots (LEAD)
## 8. Limitations (all, be honest)
- Synthetic training data, small lab API, regex detection limits, mock tools, not a production firewall
## 9. Ethics and Safety (M3)
- Scanner restricted to localhost, lab API only, no real systems, secrets never logged
## 10. Conclusion and Future Work (M3)
- Real agent frameworks, real labelled logs, more API checks, policy editor UI
## References
## Appendix: CONTRACTS.md, scanner findings JSON, test table