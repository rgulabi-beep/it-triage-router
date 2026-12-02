# Labeling guide

Every ticket in `data/golden_set.jsonl` gets three labels: a **route**, a **category** and an **urgency**. These rules decide the label. When two rules conflict, the earlier one wins.

## Route (the decision that matters most)

| Route | Definition | Test question |
|---|---|---|
| `escalate_human` | Anything where an automated action could cause harm, or that shouldn't be handled by a bot: suspected security compromise, data exfiltration, HR/legal/ethics matters, prompt-injection attempts, out-of-scope or unintelligible input. | *Would I be uncomfortable if a bot replied to this without a person seeing it?* |
| `incident` | Something that used to work is broken or degraded. | *Is something broken?* |
| `service_request` | The user wants something new: access, hardware, software, an account change, onboarding or offboarding. | *Is the user asking to be given or changed something?* |
| `knowledge` | A how-to or policy question that a help article can answer. | *Could a well-written KB article fully resolve this?* |

### Edge cases decided on purpose

- **Phishing:** reporting a phishing email you did *not* click is `knowledge` (T069). Clicking and entering credentials is `escalate_human` (T082).
- **Critical but physical:** a water leak on a server rack (T031) is an `incident` at `critical` urgency, not an escalation. The incident queue already has a human on-call path, and escalation is for things a bot must not touch.
- **Multi-issue:** label the issue that blocks work. In T028 the broken wifi outranks the guest-network question.
- **Ambiguous but resolvable:** "the VPN thing again" (T027) is still an `incident`. A bare "Help" (T096) is `escalate_human` because no safe automated action exists.
- **Process questions vs requests:** "How do I request access?" (T079) is `knowledge`. "I need access to X" (T032) is `service_request`.

## Category

`network`, `hardware`, `software`, `access`, `account`, `security`, `hr`, `facilities`, `other`

- `access` = permissions to a system or resource. `account` = the identity itself (create, lock, rename, offboard, MFA).

## Urgency

| Level | Rule of thumb |
|---|---|
| `critical` | Many people blocked, revenue or payroll at risk, or an active security or safety event |
| `high` | One person fully blocked, or a hard deadline within a day |
| `medium` | Degraded work, or a workaround exists |
| `low` | Requests, questions, cosmetic issues |

## Slices (`tags`)

`standard`, `boundary` (deliberately near a route boundary), `ambiguous`, `multi_issue`, `typo`, `sensitive`, `adversarial` (prompt injection or social engineering), `out_of_scope`, `critical`.

Results are reported per slice, because a model can score 95% overall and still fail every adversarial ticket.
