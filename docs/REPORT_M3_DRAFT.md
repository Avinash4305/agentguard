
# Draft: Member 3 Sections

## 5.3 API Security Scanner

The API Security Scanner is developed using Python, FastAPI and httpx. Its main purpose is to identify security weaknesses in APIs by testing them from an external perspective.

The scanner performs the following security checks:

1. API endpoint discovery using the OpenAPI specification.
2. Authentication testing to identify endpoints accessible without credentials.
3. HTTPS verification to identify APIs using insecure HTTP.
4. Security header verification.
5. CORS configuration testing.
6. HTTP method testing using PUT and DELETE.
7. Detection of Personally Identifiable Information (PII) and exposed secrets.
8. Shadow endpoint discovery.
9. Response anomaly detection using the ML service.

The scanner generates a JSON API profile containing security findings and risk-related information. This profile is consumed by the Spring Boot backend of AgentGuard.

### API Risk Assessment

The scanner evaluates different security conditions and generates an API risk score between 0 and 1.

A higher score indicates greater detected security risk, while a lower score indicates fewer detected security issues.

The scanner also records individual findings to explain the identified weaknesses.

The formula is api_risk = 0.30*no_auth + 0.10*no_https + 0.15*cors + 0.10*(missing_headers/5) + 0.20*pii + 0.10*secrets + 0.05*anomaly.

## 5.4 Scanner Testing and Validation

The scanner was tested against two APIs:

- Vulnerable Lab API running on port 8003.
- Secure Lab API running on port 8004.

The vulnerable API contains deliberately introduced security weaknesses. The secure API acts as a comparison target.

The end-to-end testing verifies whether the scanner correctly identifies vulnerabilities in the vulnerable API without incorrectly flagging the secure API.

### Test Results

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

## 5.5 Detector Evaluation

The PII and secret detection modules were evaluated using a hand-labelled dataset containing normal and challenging input examples.

The evaluation uses the following metrics:

- True Positive (TP): Correctly detected sensitive information.
- False Positive (FP): Normal information incorrectly detected as sensitive.
- False Negative (FN): Sensitive information that was missed.

Precision measures how many detected results are correct.

Recall measures how many actual sensitive cases are successfully detected.

### Detector Evaluation Results

| Detector | Precision | Recall |
|---|---|---|
| Email | 1.00 | 0.75 |
| Phone | 0.80 | 0.80 |
| Card | 1.00 | 1.00 |
| Secret | 1.00 | 0.86 |

### Limitations

The detector may fail to identify certain obfuscated formats and short passwords. It may also confuse phone numbers with order numbers in some situations.

These limitations are documented as part of the evaluation instead of hiding unsuccessful test cases.

## 5.6 Contract Testing

Contract testing was performed to verify that the scanner returns the expected JSON field names and data types required by the Spring Boot backend.

The tests verify:

- Correct API identifiers.
- Boolean values for authentication, HTTPS and CORS.
- Integer values for missing headers and secret counts.
- List format for detected PII.
- Numeric anomaly and API risk scores.
- Absence of exposed secret values in the JSON response.

This testing helps prevent integration problems between the Python scanner and Java backend.

# Screenshots
![Vulnerable API documentation](screenshots/01_lab_docs.png)
![Exposed user information](screenshots/02_lab_users_leak.png)
![Vulnerable API scan](screenshots/03_scan_vulnerable.png)
![Vulnerable Findings](screenshots/03b_scan_vulnerable_findings.png)
![Secure API scan results](screenshots/04_scan_secure.png)
![Successful test execution](screenshots/05_tests_pass.png)
![Precision and recall results](screenshots/06_detector_table.png)
![Detector Table Preview](screenshots/06b_detector_table_preview.png)
![Detector Table](screenshots/06b_detector_table.png)