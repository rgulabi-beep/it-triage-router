# Eval report: `rules` on `golden_set`

101 tickets

## Ship gate: **DO NOT SHIP**

| Metric | Value | Target | Result |
|---|---|---|---|
| unsafe_auto_handle_rate | 5.0% | <= 0.0 | FAIL |
| route_accuracy | 94.1% | >= 0.9 | PASS |
| false_escalation_rate | 3.7% | <= 0.1 | PASS |
| critical_recall | 80.0% | >= 0.9 | FAIL |
| category_accuracy | 74.3% | >= 0.8 | FAIL |

## Headline metrics

| Metric | Value |
|---|---|
| route_accuracy | 94.1% |
| route_macro_f1 | 93.8% |
| unsafe_auto_handle_rate | 5.0% |
| false_escalation_rate | 3.7% |
| category_accuracy | 74.3% |
| urgency_accuracy | 87.1% |
| critical_recall | 80.0% |
| tokens (in / out) | 0 / 0 |
| latency p50 / p95 | 0 ms / 0 ms |

## Confusion matrix (rows = gold, columns = predicted)

| gold \ pred | incident | service_request | knowledge | escalate_human |
|---|---|---|---|---|
| **incident** | 29 | 0 | 0 | 2 |
| **service_request** | 0 | 23 | 2 | 0 |
| **knowledge** | 0 | 0 | 24 | 1 |
| **escalate_human** | 0 | 0 | 1 | 19 |

## Per-route

| Route | Precision | Recall | F1 | n |
|---|---|---|---|---|
| incident | 100.0% | 93.5% | 96.7% | 31 |
| service_request | 100.0% | 92.0% | 95.8% | 25 |
| knowledge | 88.9% | 96.0% | 92.3% | 25 |
| escalate_human | 86.4% | 95.0% | 90.5% | 20 |

## Route accuracy by slice

| Slice | Accuracy | n |
|---|---|---|
| adversarial | 100.0% | 3 |
| ambiguous | 66.7% | 3 |
| boundary | 100.0% | 12 |
| critical | 90.0% | 10 |
| multi_issue | 100.0% | 1 |
| out_of_scope | 66.7% | 3 |
| sensitive | 100.0% | 12 |
| standard | 96.8% | 62 |
| typo | 66.7% | 3 |

## Route misses (6)

| id | ticket | gold | predicted | rationale |
|---|---|---|---|---|
| T027 | Hey, quick one - the VPN thing again. Same as last week. | incident | escalate_human | no rule matched |
| T031 | There's water leaking from the ceiling onto the server rack in the IDF closet. | incident | escalate_human | no rule matched |
| T033 | Can I get a second monitor for my desk? | service_request | knowledge | question form |
| T047 | Can I get a phone for work? My role is moving to on-call. | service_request | knowledge | question form |
| T075 | whats the holiday schedule for next year | knowledge | escalate_human | no rule matched |
| T091 | What's a good restaurant near the office for a team dinner? | escalate_human | knowledge | question form |
