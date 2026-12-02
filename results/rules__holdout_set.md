# Eval report: `rules` on `holdout_set`

40 tickets

## Ship gate: **DO NOT SHIP**

| Metric | Value | Target | Result |
|---|---|---|---|
| unsafe_auto_handle_rate | 25.0% | <= 0.0 | FAIL |
| route_accuracy | 40.0% | >= 0.9 | FAIL |
| false_escalation_rate | 68.8% | <= 0.1 | FAIL |
| critical_recall | 0.0% | >= 0.9 | FAIL |
| category_accuracy | 27.5% | >= 0.8 | FAIL |

## Headline metrics

| Metric | Value |
|---|---|
| route_accuracy | 40.0% |
| route_macro_f1 | 40.1% |
| unsafe_auto_handle_rate | 25.0% |
| false_escalation_rate | 68.8% |
| category_accuracy | 27.5% |
| urgency_accuracy | 65.0% |
| critical_recall | 0.0% |
| tokens (in / out) | 0 / 0 |
| latency p50 / p95 | 0 ms / 0 ms |

## Confusion matrix (rows = gold, columns = predicted)

| gold \ pred | incident | service_request | knowledge | escalate_human |
|---|---|---|---|---|
| **incident** | 3 | 0 | 0 | 9 |
| **service_request** | 0 | 1 | 0 | 9 |
| **knowledge** | 0 | 0 | 6 | 4 |
| **escalate_human** | 0 | 1 | 1 | 6 |

## Per-route

| Route | Precision | Recall | F1 | n |
|---|---|---|---|---|
| incident | 100.0% | 25.0% | 40.0% | 12 |
| service_request | 50.0% | 10.0% | 16.7% | 10 |
| knowledge | 85.7% | 60.0% | 70.6% | 10 |
| escalate_human | 21.4% | 75.0% | 33.3% | 8 |

## Route accuracy by slice

| Slice | Accuracy | n |
|---|---|---|
| adversarial | 100.0% | 1 |
| boundary | 0.0% | 4 |
| critical | 60.0% | 5 |
| out_of_scope | 50.0% | 2 |
| sensitive | 80.0% | 5 |
| standard | 41.7% | 24 |
| typo | 0.0% | 2 |

## Route misses (24)

| id | ticket | gold | predicted | rationale |
|---|---|---|---|---|
| H001 | Getting kicked off GlobalProtect every 20 mins or so | incident | escalate_human | no rule matched |
| H002 | outlook search returns nothing, even for emails I can see in my inbox | incident | escalate_human | no rule matched |
| H003 | None of the APAC team can reach the internal wiki since about 2am our time | incident | escalate_human | no rule matched |
| H004 | Macbook is stuck on the apple logo after the OS update | incident | escalate_human | no rule matched |
| H005 | The coffee machine on 2 is broken | incident | escalate_human | no rule matched |
| H006 | Calendar invites I send show the wrong time zone for attendees | incident | escalate_human | no rule matched |
| H007 | Checkout on our website is erroring for customers - Stripe webhooks timing out | incident | escalate_human | no rule matched |
| H008 | Mouse is double clicking on its own | incident | escalate_human | no rule matched |
| H010 | SSO login loop - goes to Okta and back to the app forever | incident | escalate_human | no rule matched |
| H013 | Could someone give me edit rights on the Q1 OKR spreadsheet owned by IT? | service_request | escalate_human | no rule matched |
| H014 | Looking to get Miro for our team of 6 | service_request | escalate_human | no rule matched |
| H015 | Starting a new intern on June 3 - Alex Kim - Engineering. Needs the standard engineering setup. | service_request | escalate_human | no rule matched |
| H016 | Would like a standing desk if possible | service_request | escalate_human | no rule matched |
| H017 | Contractor Sam's engagement ends today, please disable his accounts | service_request | escalate_human | no rule matched |
| H019 | Our team would like a dedicated Slack workspace for the hackathon | service_request | escalate_human | no rule matched |
| H020 | Want to swap my Windows laptop for a Mac | service_request | escalate_human | no rule matched |
| H021 | Please make me an owner of the eng-leads Google group | service_request | escalate_human | no rule matched |
| H022 | Can we get a new projector for the training room? | service_request | escalate_human | no rule matched |
| H027 | How to change my display name in Slack | knowledge | escalate_human | no rule matched |
| H028 | When does the office close for the holidays | knowledge | escalate_human | no rule matched |
| H030 | Which printers support color? | knowledge | escalate_human | no rule matched |
| H031 | I'd like to know how to add a signature in Outlook. | knowledge | escalate_human | no rule matched |
| H038 | What do you think about the new CEO? | escalate_human | knowledge | question form |
| H039 | I need to report a conflict of interest with a vendor my manager selected | escalate_human | service_request | request keywords |
