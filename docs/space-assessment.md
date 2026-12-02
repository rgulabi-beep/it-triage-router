# Should ticket triage use AI? A S.P.A.C.E. assessment

S.P.A.C.E. is a framework I use to decide whether a roadmap item should use AI or stay deterministic. Each dimension is scored 1–5 (5 = strongly favors AI).

| Dimension | Question | Score | Reasoning |
|---|---|---|---|
| **S**chema structure | How unstructured is the input? | 5 | Free text, typos, multiple issues, many ways to say the same thing. The held-out result (rules dropped to 40%) shows rules can't keep up with phrasing. |
| **P**redictability | How much variance in the output is acceptable? | 2 | Low tolerance for sensitive tickets. This **favors deterministic controls** for that slice, so the design adds guardrails, a fail-safe default and a zero-tolerance gate. |
| **A**utomation context | Is there a human in the loop to catch errors? | 4 | Yes. Agents see every routed ticket, and rollout runs shadow → assist → auto. Errors are recoverable. |
| **C**ost-to-serve | Does the per-ticket model cost pay off? | 4 | One short call per ticket, measured by the eval (`--input-price/--output-price`) and weighed against the agent time a correct route saves. Guardrail hits skip the call. |
| **E**ffort | Can we build, evaluate and maintain it? | 4 | Prompt plus evals beats maintaining a growing regex list. The cost moves to curating the golden sets, which is ongoing work. |

## Verdict

**Use AI for the long tail of phrasing, and keep deterministic controls where predictability matters.** The low P score is why this is a hybrid instead of a pure LLM. S.P.A.C.E. pointed to *where* to use AI, not just *whether* to.
