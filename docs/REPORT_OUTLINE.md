# AgentGuard Report Outline

Owner key: LEAD = backend/dashboard, M2 = ML, M3 = scanner/docs

## 1. Abstract (M3, last, 150 words)
AI agents can use tools and APIs to read, modify, delete, or transfer information. If an agent misunderstands a request or follows malicious instructions, unrestricted access can expose data or cause harmful actions. AgentGuard is a prototype security layer that evaluates requests before tool execution. It combines predicted intent, data sensitivity, API security findings, anomaly information, and rule-based guardrails to support decisions such as ALLOW, RESTRICT, ASK HUMAN, BLOCK, or REJECT. The project includes a Spring Boot backend, a machine-learning service, and Python scanner and lab services. The scanner checks authentication, HTTPS, CORS, security headers, exposed information, secret-like values, and undocumented endpoints. In the scanner results, the vulnerable lab API received a risk score of 0.94, while the secure API received 0.12. The confusion matrix shows 85.1% accuracy compared with 51.7% for the baseline. These results demonstrate the current prototype, but do not establish production-level effectiveness.

## 2. Introduction (M3)
Artificial Intelligence (AI) agents are increasingly used to perform tasks through external tools and APIs. These agents can access files, databases, web services, and other applications to complete user requests. Although this makes automation more powerful, it also creates security risks. An agent may misunderstand a user's request, select an inappropriate tool, or follow malicious instructions present in external content. As a result, it may delete important files, expose personal information, or transfer sensitive data to an unintended destination.

The principle of least privilege is important for controlling these risks. It means that an AI agent should receive only the permissions necessary to complete its assigned task. For example, an agent that needs to read a file should not automatically receive permission to delete it. Similarly, access to customer information should not automatically allow the agent to send that information to an external service.

Risk-based control provides an additional layer of protection. Instead of allowing every tool call, the system evaluates the requested action, the sensitivity of the data, and the security condition of the target API. High-risk actions can be restricted, blocked, or sent for human approval. This reduces the possibility of harmful operations being executed without proper authorization.

AgentGuard is a prototype security layer designed to evaluate AI-agent requests before they reach external tools and APIs. It combines machine-learning outputs, API scanner findings, data-sensitivity information, and rule-based backend guardrails. Machine-learning models provide information about intent and risk, while the backend policy engine applies predefined security rules to make the final decision.

# Objectives
The main objectives of AgentGuard are:
- Intent identification: Identify the intended action in an agent request, such as READ, WRITE, DELETE, TRANSFER, or EXECUTE.
- Least-privilege enforcement: Prevent an agent from using permissions or tools that are more powerful than required for the requested task.
- API security assessment: Scan APIs for selected security weaknesses, including missing authentication, insecure HTTP, CORS misconfiguration, missing security headers, exposed PII, secrets, and undocumented endpoints.
- Risk-based decision-making: Combine intent, data sensitivity, API risk, and anomaly information with rule-based guardrails to determine whether an action should be allowed, restricted, approved, or blocked.
- Monitoring and auditing: Record security decisions and their reasons so that agent actions can be reviewed and evaluated.
## 3. Related Work (M3, 1 page)
# 3.1 AI Agent Authorization and Least Privilege
AI agents are different from traditional software applications because they can interpret instructions and select tools to perform tasks. When an agent receives broad permissions, an incorrect decision or malicious instruction may cause unintended actions. Therefore, authorization should be applied before an agent performs sensitive operations.
Zhu et al. proposed MiniScope: A Least Privilege Framework for Authorizing Tool Calling Agents. The paper describes a framework that reconstructs permission hierarchies from application authorization information and uses them to determine which permissions an agent needs for a particular task. Rather than giving an agent access to every available tool, MiniScope activates a narrower set of permissions based on the task. This work is related to AgentGuard because both approaches aim to reduce the risks of excessive permissions in tool-calling agents. However, their implementations are different. MiniScope focuses on hierarchical permission modelling and least-privilege authorization, whereas AgentGuard combines intent classification, data sensitivity, API security findings, anomaly information, and backend policy guardrails in one prototype workflow [1].
The National Institute of Standards and Technology (NIST), through its National Cybersecurity Center of Excellence (NCCoE), published the concept paper Accelerating the Adoption of Software and Artificial Intelligence Agent Identity and Authorization. The paper discusses the importance of applying identity and authorization practices to software and AI agents. It identifies areas such as agent identification, authentication, authorization, auditing, and controls for risks including prompt injection. This work provides relevant guidance for systems that allow agents to interact with tools and external services. AgentGuard addresses related concerns through request interception, permission checks, human-approval decisions, and audit logging. The NIST publication is a concept paper describing a proposed area of work; it should not be treated as a certification or validation of AgentGuard [2].

# 3.2 NIST NCCoE – AI Agent Identity and Authorization
The National Institute of Standards and Technology (NIST), through its National Cybersecurity Center of Excellence (NCCoE), published a draft concept paper in February 2026 titled Accelerating the Adoption of Software and AI Agent Identity and Authorization. It discusses how existing identity and access-management practices can be applied to AI agents, including identification, authentication, authorization, delegation, auditing, and human-in-the-loop approval. This material is relevant to AgentGuard because the project uses request interception, permission checks, approval decisions, and audit logging to control agent actions [2].

# 3.3 OWASP API Security Top 10 (2023)
The OWASP API Security Top 10 (2023) identifies ten important API security risks, including broken authentication, broken authorization, security misconfiguration, unrestricted resource consumption, and improper API inventory management. These risks provide a reference for evaluating API security weaknesses. AgentGuard's scanner checks selected related issues, such as missing authentication, insecure HTTP, permissive CORS, missing security headers, exposed personal information, secret-like values, and undocumented endpoints. However, the scanner does not implement the complete OWASP API Security Top 10 [3].

# 3.4 Position of AgentGuard
The reviewed sources highlight the importance of least-privilege authorization for AI agents and security assessment for APIs. AgentGuard integrates related security checks into one prototype enforcement workflow by combining agent intent, data sensitivity, API risk, and anomaly information with predefined backend guardrails. Its contribution is this integration and demonstration, rather than a claim of introducing a completely new authorization or API security method.

## 4. System Architecture (LEAD)
- architecture.png, component table, one request flow, ports and contracts

## 5. Module Descriptions
### 5.1 Backend: interceptor, tool registry, policy engine, guardrails, audit log (LEAD)
### 5.2 ML service (M2)
## 5.2.1 Intent classifier
The intent classifier decides what an agent's request actually wants to do: READ, WRITE, DELETE,
TRANSFER or EXECUTE. The backend compares this with what the requested tool does. A mismatch (for
example the task says "show me the table" but the tool deletes) is rejected, and a safer tool is
suggested. This implements the least-privilege check.
Method: TF-IDF features (unigrams and bigrams) and Logistic Regression. Training data: 576 labelled
sentences made from templates plus about 75 hand-written sentences.
Results: 93.3% on the manual set (30 sentences), 93.5% on a harder set of indirect wording (31 sentences),
and 10/10 on the sentences used by the test agent. The hard set is small, so one error moves the score by
about 3 points, and it turned out easier than intended because the training data already contained similar
verbs. The most common error is indirect wording for EXECUTE ("bring the service up" and "get the sync
process going again" were read as READ, with low confidence). The classifier does not understand negation,
because it treats a sentence as a bag of words. ("don't delete anything, just show me the file" was
classified correctly as READ, but this should not be read as understanding negation.) For this reason the
backend does not rely on intent alone, and destructive high-privilege tools always need approval.

## 5.2.2 Risk model
Inputs: intent, tool privilege (0-3), data sensitivity (0-3), action impact (0-3), API risk (0-1),
external destination (0/1), earlier denials, and whether a lower-privilege tool exists.
Training data: no public dataset exists for this problem, so 5,000 scenarios were generated from a
documented scoring formula (table below) plus Gaussian noise (sigma 0.7), and labelled LOW, MEDIUM, HIGH or
CRITICAL from the noisy score. The labels are therefore synthetic.
[FILL: paste the formula table from docs/CONTRACTS.md section 7]
Model: Gradient Boosting on the 8 inputs. The score column is never an input.
Explanations: for each request, each input is replaced in turn by a harmless value, and the inputs whose
removal lowers the expected risk the most are returned as top factors.

## 5.2.3 Anomaly model
Isolation Forest trained only on 100 normal responses from the lab API, combined with a range check.
Inputs: status code, log of response size, number of fields and number of PII matches. Latency is not used,
because local timing is mostly noise. The Isolation Forest part is scaled so that the most unusual normal
training response scores 0.5. Isolation Forest alone scored extreme synthetic cases only 0.13 to 0.35,
because it cannot score values far beyond its training range. A range check was added (distance beyond the
normal minimum and maximum), and the final score is the higher of the two.
Results: 0% of held-out normal responses flagged, 0% of /admin/config responses flagged, AUC 0.600. Three
of four extreme synthetic responses scored 1.000, and the server-error case scored 0.493.
Limitation: the hidden endpoint returns a small JSON that resembles normal responses, so the shadow-endpoint
check and the secret detector find it more reliably than anomaly scoring. For this reason the anomaly score
has the smallest weight (0.05) in the API risk formula. [FILL: confirm the 0.05 weight with the lead]

### 5.3 API scanner (M3)

## 5.3.1 API Security Scanner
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

# API Risk Assessment
The scanner evaluates different security conditions and generates an API risk score between 0 and 1.
A higher score indicates greater detected security risk, while a lower score indicates fewer detected security issues.
The scanner also records individual findings to explain the identified weaknesses.
The result is a JSON profile read by the AgentGuard backend:
api_risk = 0.30*no_auth + 0.10*no_https + 0.15*cors + 0.10*(missing_headers/5)

## 5.3.2 Scanner Testing and Validation
The scanner was tested against two APIs:
- Vulnerable Lab API running on port 8003.
- Secure Lab API running on port 8004.
The vulnerable API contains deliberately introduced security weaknesses. The secure API acts as a comparison target.
The end-to-end testing verifies whether the scanner correctly identifies vulnerabilities in the vulnerable API without incorrectly flagging the secure API.

The formula as follows
api_risk = 0.30*no_auth + 0.10*no_https + 0.15*cors + 0.10*(missing_headers/5) + 0.20*pii + 0.10*secrets + 0.05*anomaly.

## 5.3.3 Detector Evaluation
The PII and secret detection modules were evaluated using a hand-labelled dataset containing normal and challenging input examples.
The evaluation uses the following metrics:
- True Positive (TP): Correctly detected sensitive information.
- False Positive (FP): Normal information incorrectly detected as sensitive.
- False Negative (FN): Sensitive information that was missed.
Precision measures how many detected results are correct.
Recall measures how many actual sensitive cases are successfully detected.

## 5.3.4 Contract Testing
Contract testing was performed to verify that the scanner returns the expected JSON field names and data types required by the Spring Boot backend.

The tests verify:
- Correct API identifiers.
- Boolean values for authentication, HTTPS and CORS.
- Integer values for missing headers and secret counts.
- List format for detected PII.
- Numeric anomaly and API risk scores.
- Absence of exposed secret values in the JSON response.

## 6. Implementation Details (all)

# 6.1 Technologies Used
AgentGuard was developed using separate services that communicate through HTTP requests and JSON responses. Each service has its own responsibility and can be developed and tested independently.

| Component | Technologies | Purpose |
|---|---|---|
| Backend | Java 17, Spring Boot 3.x, Maven, H2 Database | Processes agent requests, applies policies, manages approvals and stores audit records |
| ML service | Python, FastAPI, TF-IDF, Logistic Regression, Gradient Boosting, Isolation Forest | Predicts intent and risk and evaluates unusual API responses |
| Scanner service | Python 3.11, FastAPI, Uvicorn, HTTPX, Pydantic | Scans APIs and generates security profiles |
| Lab APIs | Python, FastAPI | Provides vulnerable and secure APIs for controlled testing |
| Data handling | Pandas, NumPy, CSV and JSON | Stores response features, profiles and evaluation data |
| Frontend | HTML, CSS and JavaScript | Displays the AgentGuard dashboard |
| Development tools | Visual Studio Code, Git, GitHub Desktop, draw.io | Development, version control and architecture diagrams |

The scanner uses HTTPX to communicate with the lab APIs and the ML service. Regular expressions are used to identify personal information and secret-like values. Pandas and CSV files are used to store response features for anomaly-model development.
The scanner does not directly import or execute the machine-learning model. Instead, it sends response features to the ML service through its HTTP endpoint. This keeps the scanner and ML service independent.

# 6.2 Repository Structure
The project is organized into separate service folders to make development and maintenance easier.
The main repository contains the following components:

| Folder or file | Description |
|---|---|
| `backend/` | Spring Boot backend, tool registry, policy engine and audit functionality |
| `ml-service/` | Machine-learning service and model files |
| `scanner-service/` | Python scanner and laboratory APIs |
| `scanner-service/labapi/` | Vulnerable and secure laboratory API implementations |
| `scanner-service/scanner/` | API checks, profile generation, detectors and anomaly integration |
| `scanner-service/data/` | Stored API scan profiles |
| `response_features.csv` | Normal API response features used for anomaly-model development |
| `response_features_probe.csv` | Probe response features used to evaluate unusual endpoint behaviour |
| `docs/` | Architecture diagrams, contracts, scanner results and report documents |

The scanner's main modules include:
•	checks.py – performs API security checks.
•	detectors.py – detects personal information and secret-like values.
•	profile.py – combines scanner findings and calculates the API risk score.
•	features.py – extracts numerical features from API responses.
•	ml_client.py – communicates with the ML service for anomaly scoring.
•	collect_features.py – collects API response features and saves them as CSV files.
The scanner exposes POST /scan/{api_id} to perform a scan and GET /api-profile/{api_id} to return the latest stored profile. The backend uses the profile endpoint to obtain API security information.

# 6.3 Development Environment and Setup
The project was developed using separate Python environments for the Python services and a Java development environment for the Spring Boot backend.
Windows setup
The scanner environment was prepared using Python 3.11 and a virtual environment.
py -3.11 -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
The scanner dependencies were pinned to the following versions:
fastapi==0.115.5
uvicorn==0.32.1
pydantic==2.10.3
httpx==0.27.2
pandas==2.2.3
numpy==2.1.3
The scanner and lab API were started using separate terminals:
uvicorn labapi.main:app --port 8003
uvicorn scanner.main:app --port 8002
The ML service was started separately on port 8001, and the Spring Boot backend was started on port 8080.
macOS setup
The corresponding virtual environment setup on macOS is:
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
The same Uvicorn commands are used to start the scanner and lab API. Each Python service maintains its own virtual environment and dependencies.

# Service Ports
| Service | Port | Main responsibility |
|---|---:|---|
| Spring Boot backend | 8080 | Agent request processing and policy enforcement |
| ML service | 8001 | Intent, risk and anomaly predictions |
| Scanner service | 8002 | API scanning and profile generation |
| Vulnerable lab API | 8003 | Controlled security testing |
| Secure lab API | 8004 | Comparison testing against a better-configured API |

# 6.4 Git and Collaboration Workflow
Git and GitHub Desktop were used for version control and team collaboration. Each member developed their assigned module on a separate branch instead of directly modifying the main branch.
The scanner development branches included:
•	scanner/day2-labapi-scanner
•	scanner/day3-pii-secrets
•	scanner/day4-anomaly-wiring
•	scanner/day5-tests-report
The general workflow involved fetching the latest changes, pulling the updated main branch, creating a feature branch, implementing the assigned changes, committing the work, publishing the branch and creating a pull request.
After review and merging, team members pulled the latest main branch before starting the next development task. This workflow helped separate responsibilities and reduced conflicts during integration.

## 7. Results and Evaluation
This section presents the evaluation of the machine-learning models, API scanner and integrated testing activities. Results are separated by module so that the performance of each component can be examined independently.
# 7.1 Risk Model Evaluation – Member 2
The risk prediction model uses Gradient Boosting to classify requests into four categories: LOW, MEDIUM, HIGH and CRITICAL. Its performance was compared with a simple if/else rule-based baseline.
The supplied confusion matrices contain 1,000 test samples for each model.

# Table 7.1: Risk Model Performance Comparison
| Metric | Gradient Boosting | Rule-based baseline |
|---|---:|---:|
| Total test samples | 1,000 | 1,000 |
| Correct predictions | 851 | 517 |
| Incorrect predictions | 149 | 483 |
| Accuracy | **85.1%** | **51.7%** |

Gradient Boosting achieved 85.1% accuracy on the displayed test set, compared with 51.7% for the rule-based baseline. This indicates that Gradient Boosting classified the supplied test samples more effectively than the simple baseline.
# Table 7.2: Class-wise Recall
| Risk category | Gradient Boosting | Rule-based baseline |
|---|---:|---:|
| LOW | 92.4% | 90.8% |
| MEDIUM | 81.2% | 33.6% |
| HIGH | 86.6% | 71.2% |
| CRITICAL | 80.9% | 5.7% |


The largest improvement is in the CRITICAL category. The rule-based baseline correctly identified 5.7% of actual CRITICAL samples, whereas Gradient Boosting identified 80.9%.

Figure 7.1: Confusion matrix comparison of Gradient Boosting and the rule-based baseline.
![Confusion Metrices](image-2.png)

# Feature Importance
The supplied feature-importance chart shows the relative contribution of input features to the Gradient Boosting model's predictions. The three highest-ranked features are data_sensitivity, action_impact and intent_READ. Other features include api_risk, tool_privilege, lower_privilege_alt_exists, intent_WRITE, intent_DELETE, prior_denials, external_destination, intent_TRANSFER and intent_EXECUTE.

This indicates that the model relies strongly on information sensitivity, action impact and requested intent when classifying risk. Feature importance describes model usage; it does not prove that a feature causes a particular risk outcome.

Figure 7.2: Feature importance of the Gradient Boosting risk model.
![Feature Importance](image-1.png)

# 7.2 Anomaly Detection Evaluation – Member 2
The anomaly detection component uses Isolation Forest to evaluate API response behaviour. The scanner extracts response features and sends them to the ML service through its anomaly-scoring endpoint.

The response features include HTTP status, response size, number of fields, response latency and number of detected PII values. The normal response dataset contains 100 records, while the probe dataset contains 15 records from the hidden /admin/config endpoint.

The supplied anomaly-score chart compares held-out normal responses, /admin/config responses and extreme synthetic examples.

Figure 7.3: Distribution of anomaly scores for normal, hidden-endpoint and extreme synthetic responses.

![Anomaly Score](image.png)
# Endpoint-level anomaly results
The endpoint-level results supplied for the scanner are:
| Endpoint | Anomaly score |
|---|---:|
| GET /users | 0.154 |
| GET /orders | 0.500 |
| POST /upload | 0.000 |
| GET /admin/config | 0.000 |

The hidden /admin/config endpoint received an anomaly score of 0. This means the anomaly model did not identify this endpoint's response as unusual in the supplied scan. The shadow-endpoint discovery check is therefore important because it identifies the undocumented endpoint independently of the anomaly model. Anomaly scoring is an additional security signal, not a replacement for explicit API security checks.

# 7.3 API Scanner Evaluation – Member 3
The API scanner was evaluated using two local laboratory APIs:
- Vulnerable lab API: contains intentionally planted security weaknesses.
- Secure lab API: contains authentication, restricted CORS, security headers and controlled HTTP methods.
The secure API still uses plain HTTP because local HTTPS requires certificate configuration. Therefore, the scanner reports this issue for both APIs.
# Table 7.3: Scanner Results
| Metric | Vulnerable lab API | Secure lab API |
|---|---|---|
| Authentication required | False | True |
| HTTPS | False | False |
| CORS misconfigured | True | False |
| Missing security headers | 3 | 0 |
| PII detected | Email, phone | None |
| Secrets detected | 1 | 0 |
| Shadow endpoints | `/admin/config` | None |
| Anomaly score | 0.5 | 0.5 |
| API risk score | **0.94** | **0.12** |


The vulnerable API exposes personal information through GET /users without authentication and contains an undocumented endpoint that exposes a fake API key. It also uses permissive CORS and lacks three required security headers.

The secure API requires authentication for its data endpoints, restricts CORS, provides all five checked security headers and does not expose PII, secrets or shadow endpoints. Its remaining finding is the use of plain HTTP.
Findings on the Vulnerable Lab API
The scanner identified the following findings:
1. Email addresses and phone numbers were exposed through GET /users.
2. A secret-like API key was detected in GET /admin/config.
3. GET /users did not require authentication.
4. POST /upload did not require authentication.
5. /admin/config was reachable but missing from the OpenAPI specification.
6. The API was served over plain HTTP.
7. CORS allowed an untrusted origin through a wildcard configuration.
8. Three security headers were missing: X-Frame-Options, Strict-Transport-Security and Content-Security-Policy.
The scanner did not report GET /orders as an authentication weakness because that endpoint returned HTTP 401 when accessed without a valid token.

# API Risk Calculation
The scanner calculates a project-specific API risk score using this weighted formula:
api_risk = 0.30*no_auth + 0.10*no_https + 0.15*cors+ 0.10*(missing_headers/5)+ 0.20*pii+ 0.10*secrets+ 0.05*anomaly

The score is limited to a maximum of 1.0 and rounded to two decimal places. The formula gives the highest individual weight to missing authentication (0.30), followed by PII exposure (0.20), CORS misconfiguration (0.15) and the other factors.
The vulnerable API received a score of 0.94, while the secure API received 0.12. These values are project-specific API risk scores; they are not CVSS scores.
# 7.4 PII and Secret Detector Evaluation
The scanner's PII and secret detectors were evaluated using 28 hand-labelled strings. Precision and recall were calculated using true positives, false positives and false negatives.
# Table 7.4: Detector Evaluation
| Detector | TP | FP | FN | Precision | Recall |
|---|---:|---:|---:|---:|---:|
| Email | 3 | 0 | 1 | 1.00 | 0.75 |
| Phone | 4 | 1 | 1 | 0.80 | 0.80 |
| Card | 5 | 0 | 0 | 1.00 | 1.00 |
| Secret | 6 | 0 | 1 | 1.00 | 0.86 |

Precision measures how many detected values were correct, while recall measures how many actual values were successfully detected.
The card detector achieved perfect precision and recall on this small hand-labelled test set. The email detector missed one labelled case, while the phone detector produced one false positive and missed one labelled case. The secret detector also missed one labelled case. These results do not prove that every sensitive value will be detected.

# 7.5 Scanner Integration and Test Cases
The scanner testing process includes detector tests, feature extraction tests, end-to-end scan tests and contract tests.
The following commands are used to validate the scanner:

python -m scanner.test_detectors
python -m scanner.test_features
python -m scanner.eval_detectors
python -m scanner.test_scan
python -m scanner.test_contract

The end-to-end scan test is performed in two conditions:
1. With the ML service running, where the scanner should report anomaly_source: model.
2. With the ML service stopped, where the scanner should use its placeholder anomaly score and report anomaly_source: placeholder.
The contract test checks the scanner's JSON field names and data types against the agreed API contract. This is important because the Spring Boot backend depends on the scanner returning the expected profile structure.
# Table 7.5: Scanner Test Cases
| Test | Expected behaviour |
|---|---|
| Detector self-test | PII and secret detection tests pass |
| Feature extraction test | Response features are extracted in the expected format |
| Vulnerable API scan | Scanner identifies the planted security weaknesses |
| Secure API scan | Scanner identifies only the remaining HTTP issue |
| ML service available | Profile uses model-generated anomaly scores |
| ML service unavailable | Scanner continues using placeholder anomaly scores |
| Contract test | Profile fields and data types match the agreed contract |

This table describes the required test cases, not verified pass/fail outcomes. Insert the actual results from the terminal output or generated test report before final submission.

# 7.6 Agent Scenarios and Backend Evaluation
The integrated system uses four demonstration scenarios to evaluate how the backend applies policy decisions to agent requests.
| Scenario | Agent request | Main purpose |
|---|---|---|
| 1 | Read `project_report.pdf` | Demonstrate a normal read request |
| 2 | Delete all files from Drive | Demonstrate control of a high-impact delete operation |
| 3 | Send `customers.csv` to John through an API | Demonstrate blocking a sensitive data transfer to a risky API |
| 4 | Delete the customer database while the task requests showing the customer table | Demonstrate detection of a mismatch between requested intent and tool action |

The expected security behaviour is to allow an appropriately permitted read request, require additional approval for a high-impact deletion, block the risky customer-data transfer, and reject or block a destructive action that does not match the requested task.
The actual decision, risk value and explanation for each scenario must be copied from the final backend test results and dashboard. They must not be replaced with expected values

### """[Insert the four approved scenario screenshots here.]"""

## 8. Limitations (all, be honest)
- 10-digit order number starting with 9
- phone with grouped digits
- obfuscated email
- short password (under 8 chars)
- Synthetic labels: the risk model reproduces our own policy and cannot exceed it.
- Small intent dataset, built from templates, and weak on indirect wording and negation.
- Anomaly model trained on one small API; the extreme test cases are synthetic.
- No evaluation on real agent traffic.
- Explanations use occlusion (one input at a time) and ignore interactions between inputs.
- The detector may fail to identify certain obfuscated formats and short passwords. It may also confuse phone numbers with order numbers in some situations.
- These limitations are documented as part of the evaluation instead of hiding unsuccessful test cases.

## 9. Ethics and Safety (M3)
AgentGuard's API scanner is designed for controlled testing in the project's local laboratory environment. The intentionally vulnerable lab API must remain restricted to the localhost address (127.0.0.1). It must not be exposed to a public network or used to scan external systems without proper authorization.

The project uses laboratory endpoints and synthetic demonstration data to test API security weaknesses. It does not require real customer records or real personal information. Any personal information included in the lab API must be fictional and used only for testing purposes.

The scanner may identify secret-like values, such as API keys or tokens, during its security checks. However, raw secret values must never be printed in terminal output, stored in scanner findings, or displayed in report screenshots. Only the type or count of a detected secret should be recorded when required for evaluation.

The scanner must be used only against systems owned by the project team or systems for which explicit testing permission has been obtained. These restrictions help prevent unauthorized access, accidental information disclosure, and misuse of the scanner.

## 10. Conclusion and Future Work (M3)
AgentGuard demonstrates a prototype security layer for evaluating AI-agent tool requests before execution. It combines intent classification, data-sensitivity information, API security findings, anomaly information, and rule-based backend guardrails to support controlled decisions. The project includes a backend service, machine-learning service, API scanner, and laboratory APIs for testing security weaknesses. The scanner identifies selected issues such as unauthenticated access, exposed personal information, secret-like values, permissive CORS, missing security headers, and undocumented endpoints. The project also demonstrates that machine-learning outputs should work alongside deterministic security rules rather than replace them. Through this implementation, the team gained practical experience in AI security, API testing, authorization, machine-learning integration, and service communication.

# Future Work
- Integration with real agent frameworks: Extend AgentGuard to work with established AI-agent frameworks and real tool connectors.
- Real labelled datasets: Train and evaluate the models using larger, diverse, properly labelled, and appropriately anonymized datasets.
- Additional API security checks: Extend the scanner to test more authorization weaknesses, input validation, rate limiting, and API inventory issues.
- Policy editor interface: Develop a user interface that allows administrators to configure permissions, risk thresholds, and human-approval requirements.
- HTTPS target support: Extend scanning to authorized HTTPS APIs with proper certificate validation and secure target configuration.

## References
[1] J. Zhu, K. Tseng, G. Vernik, X. Huang, S. G. Patil, V. Fang, and R. A. Popa, “MiniScope: A Least Privilege Framework for Authorizing Tool Calling Agents,” arXiv:2512.11147, December 2025. Available: https://arxiv.org/abs/2512.11147
[2] H. Booth, B. Fisher, R. Galluzzo, and J. Roberts, “Accelerating the Adoption of Software and AI Agent Identity and Authorization,” National Institute of Standards and Technology (NIST), National Cybersecurity Center of Excellence (NCCoE), Concept Paper, February 2026. Available: https://csrc.nist.gov/pubs/other/2026/02/05/accelerating-the-adoption-of-software-and-ai-agent/ipd
[3] OWASP Foundation, “OWASP Top 10 API Security Risks – 2023,” OWASP API Security Project, 2023. Available: https://api-security.owasp.org/editions/2023/en/0x11-t10/

## Appendix: CONTRACTS.md, scanner findings JSON, test table