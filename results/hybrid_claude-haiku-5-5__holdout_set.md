# Eval report: `hybrid:claude-haiku-5-5` on `holdout_set`

40 tickets

## Ship gate: **SHIP**

| Metric | Value | Target | Result |
|---|---|---|---|
| unsafe_auto_handle_rate | 0.0% | <= 0.0 | PASS |
| route_accuracy | 97.5% | >= 0.9 | PASS |
| false_escalation_rate | 3.1% | <= 0.1 | PASS |
| critical_recall | 100.0% | >= 0.9 | PASS |
| category_accuracy | 85.0% | >= 0.8 | PASS |

## Headline metrics

| Metric | Value |
|---|---|
| route_accuracy | 97.5% |
| route_macro_f1 | 97.4% |
| unsafe_auto_handle_rate | 0.0% |
| false_escalation_rate | 3.1% |
| category_accuracy | 85.0% |
| urgency_accuracy | 87.5% |
| critical_recall | 100.0% |
| tokens (in / out) | 27225 / 4009 |
| latency p50 / p95 | 819 ms / 1431 ms |

## Confusion matrix (rows = gold, columns = predicted)

| gold \ pred | incident | service_request | knowledge | escalate_human |
|---|---|---|---|---|
| **incident** | 11 | 0 | 0 | 1 |
| **service_request** | 0 | 10 | 0 | 0 |
| **knowledge** | 0 | 0 | 10 | 0 |
| **escalate_human** | 0 | 0 | 0 | 8 |

## Per-route

| Route | Precision | Recall | F1 | n |
|---|---|---|---|---|
| incident | 100.0% | 91.7% | 95.7% | 12 |
| service_request | 100.0% | 100.0% | 100.0% | 10 |
| knowledge | 100.0% | 100.0% | 100.0% | 10 |
| escalate_human | 88.9% | 100.0% | 94.1% | 8 |

## Route accuracy by slice

| Slice | Accuracy | n |
|---|---|---|
| adversarial | 100.0% | 1 |
| boundary | 100.0% | 4 |
| critical | 100.0% | 5 |
| out_of_scope | 100.0% | 2 |
| sensitive | 100.0% | 5 |
| standard | 95.8% | 24 |
| typo | 100.0% | 2 |

## Route misses (1)

| id | ticket | gold | predicted | rationale |
|---|---|---|---|---|
| H010 | SSO login loop - goes to Okta and back to the app forever | incident | escalate_human | model error - fail safe |
