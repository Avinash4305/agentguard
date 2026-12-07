# Draft: Member 2 sections (section 5.2 ML service, plus results in section 7)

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

## 7.2 Risk model results
| Model | Accuracy | Macro F1 | Unsafe caught | Unsafe missed | Within one level |
|---|---|---|---|---|---|
| Gradient Boosting (ours) | 0.851 | 0.853 | 0.957 | 0.043 | 1.000 |
| Random Forest | 0.849 | 0.852 | 0.952 | 0.048 | 1.000 |
| Baseline A: simple if/else rules | 0.517 | 0.440 | 0.784 | 0.216 | 0.949 |
| Baseline B: formula (teacher, upper bound) | 0.876 | 0.879 | 0.963 | 0.037 | 1.000 |

Gradient Boosting reached 85.1% accuracy and missed 4.3% of the HIGH and CRITICAL cases, compared with
21.6% for hand-written if/else rules. The formula that generated the labels scores 87.6%. It is an upper
bound and not a fair competitor, because the model learns its labels from that formula. The model's value is
that it learns the policy from examples (the same pipeline would work with real labelled logs), outputs
probabilities, explains each decision, and clearly outperforms rules written without the formula. The
simple rules caught only 5.7% of CRITICAL cases, against 80.9% for the model.
Edge cases: 12/12 passed, plus one robustness check (an intent label never seen in training did not crash
the service). No dangerous case was predicted LOW. "Send internal file via vulnerable API" was predicted HIGH
and not CRITICAL, which is within the accepted range; the expected levels are human judgement, not ground truth.
Sanity check: raising any danger input lowered the predicted risk in at most 0.2% of cases.

| Input removed | Accuracy | Unsafe missed |
|---|---|---|
| none (full model) | 0.851 | 0.043 |
| api_risk | 0.795 | 0.056 |
| data_sensitivity | 0.642 | 0.091 |
| intent | 0.843 | 0.045 |
| external_destination | 0.853 | 0.048 |
| prior_denials | 0.833 | 0.045 |

Ablation: removing the API risk input raised the share of missed unsafe cases from 4.3% to 5.6%, and
removing data sensitivity raised it from 4.3% to 9.1%. Removing intent changed little (0.843), probably
because tool privilege and action impact already carry much of the same information. Because the labels
use all inputs, this shows that the pipeline uses each signal and not that the formula is correct.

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

## Limitations (ML part)
- Synthetic labels: the risk model reproduces our own policy and cannot exceed it.
- Small intent dataset, built from templates, and weak on indirect wording and negation.
- Anomaly model trained on one small API; the extreme test cases are synthetic.
- No evaluation on real agent traffic.
- Explanations use occlusion (one input at a time) and ignore interactions between inputs.