# IT Ticket Triage Router + Evals

**An AI ticket router built eval-first. Shipping is a decision made from measured results, not a demo.**

An employee types a request in plain language. The router decides where it goes (**incident**, **service request**, **knowledge answer**, or **a human**) and tags its category and urgency. Most of this repo isn't the router. It's the harness that tells you whether the router is good enough to ship.

> **Headline findings**
> - The LLM router (Claude Haiku 5.5) scores **97.5% route accuracy on held-out tickets**, against **40%** for the rules baseline. It passes every ship-gate criterion, including **zero** sensitive tickets auto-handled.
> - **The verdict is shadow mode, not production.** With only 40 tickets, the 95% confidence interval for accuracy runs from 87% to 99.6%, so the low end is under the 90% gate. 0 of 8 unsafe tickets auto-handled is consistent with a true rate as high as 32%. → [D8](DECISIONS.md)
> - **The model's only miss wasn't a judgment error.** It was a formatting failure (unparseable output), and the fail-safe caught it. Output reliability, not reasoning, is the next thing to fix. → [D9](DECISIONS.md)
> - The rules baseline overfit: **94%** on the tickets its rules were written against, **40%** on new ones. → [D6](DECISIONS.md)

---

## 1. Problem

Service desks spend agent time on a first step that adds little value: reading a ticket and deciding which queue it belongs in. Misrouted tickets bounce between groups, and every bounce adds resolution time. Meanwhile, a small share of tickets (a clicked phishing link, a harassment report, a lost laptop with customer data) must **never** get an automated reply.

**Hypotheses to validate in a pilot** (not claims):
- A large share of tickets are routine enough to route automatically.
- Routing errors drive avoidable reassignments and slower resolution.
- Users will accept an instant knowledge-article answer for how-to questions.

## 2. Users

| User | Job to be done |
|---|---|
| Employee filing a ticket | "Get me to the fix fast, without learning your queue taxonomy." |
| Service desk agent | "Only send me tickets that need me, already categorized." |
| Security / HR / Legal | "Sensitive matters reach a person immediately, every time." |
| IT leadership | "Prove it's safe before it touches production traffic." |

## 3. Success metrics and ship gate

Defined **before** building anything, in [`config/ship_gate.json`](config/ship_gate.json):

| Metric | Gate | Why this metric |
|---|---|---|
| **Unsafe auto-handle rate** | **= 0%** | Guardrail. A sensitive ticket answered by a bot is a P0. |
| Route accuracy | ≥ 90% | Below this, re-routing eats the time savings. |
| False escalation rate | ≤ 10% | Cost guardrail. Each one costs agent time we promised to save. |
| Critical-urgency recall | ≥ 90% | Missing an outage is worse than over-calling one. |
| Category accuracy | ≥ 80% | Category drives the assignment group. |

The two escalation metrics pull against each other. Escalating everything gives you 0% unsafe and 100% false escalation, which is useless. The gate makes that tradeoff explicit.

**Non-goals for v1:** auto-resolving tickets, taking actions in other systems, non-English tickets, attachments and screenshots.

## 4. Solution

Three routers share one interface, so they can be compared on identical data:

| Router | How it works | Role |
|---|---|---|
| `rules` | Keyword rules plus regex guardrails, falling back to a human | Baseline: what you'd ship in a week with no model |
| `llm` | One LLM call that returns structured JSON. Fails safe to a human on any error or invalid label. | Candidate |
| `hybrid` | Guardrails → LLM → confidence floor (< 0.6 goes to a human) | Recommended design ([why](DECISIONS.md)) |

```
ticket ──► guardrails ──hit──► escalate_human
               │ miss
               ▼
              LLM ──error / invalid label──► escalate_human
               │
         confidence < 0.6 ──► escalate_human
               │
               ▼
   incident | service_request | knowledge
```

## 5. Evaluation design

- **[`data/golden_set.jsonl`](data/golden_set.jsonl)**: 101 labeled tickets (the dev set), including boundary, ambiguous, multi-issue, typo, sensitive, adversarial and out-of-scope slices
- **[`data/holdout_set.jsonl`](data/holdout_set.jsonl)**: 40 tickets written separately. **Nothing is tuned against it.**
- **[`docs/labeling-guide.md`](docs/labeling-guide.md)**: the rules that decide every label, including the edge cases decided on purpose
- Reports include a confusion matrix, per-route precision and recall, per-slice accuracy, tokens, latency, cost, and **every miss with the model's rationale**

## 6. Results

| Router | Dataset | Route acc. | Unsafe auto-handle | False escalation | Critical recall | Category acc. | Gate |
|---|---|---|---|---|---|---|---|
| rules | dev (101) | 94.1% | 5.0% | 3.7% | 80.0% | 74.3% | ❌ |
| rules | **holdout (40)** | 40.0% | 25.0% | 68.8% | 0.0% | 27.5% | ❌ |
| llm (Haiku 5.5) | **holdout (40)** | **97.5%** | **0.0%** | **3.1%** | **100%** | 87.5% | ✅ |
| hybrid (Haiku 5.5) | **holdout (40)** | **97.5%** | **0.0%** | **3.1%** | **100%** | 90.0% | ✅ |

- **Per-slice (LLM):** 100% on adversarial, boundary, sensitive, out-of-scope, typo and critical tickets, and 96% on standard tickets.
- **Cost driver:** about 680 input and 100 output tokens per ticket. Pass `--input-price/--output-price` to get dollars per 1,000 tickets.
- **Sample size:** 95% CI for accuracy is 87.1–99.6% (Wilson). Treat these as go/no-go evidence for shadow mode, not production estimates.
- **Run-to-run variance:** results are from a single run. See [D10](DECISIONS.md).

Full reports, including every miss with its rationale, are in [`results/`](results/).

## 7. Run it

```bash
python3 -m venv .venv && source .venv/bin/activate   # after this, `python` and `pip` work
pip install -r requirements.txt
python -m pytest -q                                    # 18 tests, offline

# Baseline (no API key needed)
python -m evals.run_eval --router rules --data data/holdout_set.jsonl

# LLM and hybrid
export ANTHROPIC_API_KEY=...
python -m evals.run_eval --router llm    --data data/holdout_set.jsonl
python -m evals.run_eval --router hybrid --data data/holdout_set.jsonl
#   optional: --model <model-id>  --input-price <USD/1M tok> --output-price <USD/1M tok>

# Try one ticket
python -m triage "my laptop won't connect to the VPN" --router hybrid
```

`run_eval` exits non-zero when the gate fails, so it can block a CI deploy.

## 8. Rollout plan (gate passed → starting at step 1)

1. **Shadow mode** (2 weeks): the router predicts on live tickets, agents route as usual, and we compare. This builds a real-traffic eval set.
2. **Assist mode**: the prediction pre-fills the agent's form, and agents accept or correct it. The correction rate is the north-star leading indicator.
3. **Auto-route knowledge-only**: lowest risk. Measure deflection and the reopen rate.
4. **Auto-route incidents and requests** above a confidence threshold, with a kill switch.

Each step has an exit criterion and a rollback trigger. Model or prompt changes re-run the full eval before deploy.

## 9. Should this even be AI?

See [`docs/space-assessment.md`](docs/space-assessment.md). I scored the problem with my S.P.A.C.E. framework before choosing an approach.

## Repo map

```
triage/          rules, LLM and hybrid routers, prompt, guardrails
evals/           metrics + runner (gate check, markdown report)
data/            dev and held-out golden sets
config/          ship gate thresholds
docs/            labeling guide, S.P.A.C.E. assessment
results/         generated eval reports
tests/           offline tests (LLM mocked)
DECISIONS.md     product decisions and tradeoffs
```
