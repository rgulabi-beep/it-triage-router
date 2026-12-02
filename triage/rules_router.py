"""Baseline: a keyword/rules router.

This is what a team could ship in a week with no model. It's the bar the
LLM has to clear by enough to justify its cost, latency and risk.
"""
from __future__ import annotations

import re

from . import guardrails
from .schema import Prediction

KNOWLEDGE = re.compile(
    r"^\s*(how|what|what's|whats|where|who|when|is|are|does|do|can i|should i)\b.*", re.I)
REQUEST = re.compile(
    r"\b(need|request(ing)?|please (add|give|install|create|provision|upgrade|set up|revoke)|"
    r"can (i|you) (get|set up|rename)|pls add|add me|install|new hire|offboard|license|access to|"
    r"loaner|provision)\b", re.I)
BROKEN = re.compile(
    r"\b(won'?t|can'?t|cannot|isn'?t|aren'?t|not working|stopped|crash(es|ing)?|down|fail(ed|ing)?|"
    r"error|errors|bounc|slow|drops?|dropping|flicker|locked|cracked|jammed|leak|no dial tone|"
    r"dies|cuts out|sticking|never arrives|expired|loud|hot|disk full|black)\b", re.I)

CATEGORY_KEYWORDS: list[tuple[str, re.Pattern]] = [
    ("security", re.compile(r"phish|encrypt|malware|virus|security|chatgpt|ai tools", re.I)),
    ("hr", re.compile(r"pto|benefit|holiday|payroll policy|remote(ly)? from|hr\b", re.I)),
    ("facilities", re.compile(r"badge|desk|chair|conference room|office move|ceiling|leak|book a", re.I)),
    ("account", re.compile(r"locked|mfa|password|new hire|offboard|mailbox|distribution list|rename my account|quota", re.I)),
    ("access", re.compile(r"access|admin rights|add me|permission|repo|jira project|channel|group", re.I)),
    ("network", re.compile(r"vpn|wifi|wi-fi|network|internet|shared drive|\\\\|email to external|550", re.I)),
    ("hardware", re.compile(r"laptop|monitor|keyboard|printer|print|battery|charger|dock|headset|phone for work|serial|fan|screen|display|hdmi|macbook", re.I)),
    ("software", re.compile(r"outlook|zoom|slack|teams|excel|salesforce|jira|jenkins|tableau|adobe|gmail|workday|portal|app|install", re.I)),
]

CRITICAL = re.compile(r"whole|everyone|every team|entire|all of us|\b\d{2,} people|payroll|quarter close|server rack", re.I)
HIGH = re.compile(r"can'?t sign in to anything|in \d+ min|for everyone|last hour|tailgat|revoke all|expired|asap|urgent", re.I)
MEDIUM = re.compile(r"won'?t|can'?t|crash|slow|locked|failing|cracked|not sending|spinning|approved|for q\d|contractor|all-hands", re.I)


def _category(text: str) -> str:
    for cat, pattern in CATEGORY_KEYWORDS:
        if pattern.search(text):
            return cat
    return "other"


def _urgency(text: str, route: str) -> str:
    if CRITICAL.search(text):
        return "critical"
    if HIGH.search(text):
        return "high"
    if route in ("knowledge",):
        return "low"
    if MEDIUM.search(text):
        return "medium"
    return "low"


class RulesRouter:
    name = "rules"

    def route(self, text: str) -> Prediction:
        hit = guardrails.check(text)
        if hit:
            rule, category, urgency = hit
            return Prediction("escalate_human", category, urgency, 1.0, f"guardrail:{rule}")

        if KNOWLEDGE.match(text) and "?" in text and not BROKEN.search(text.split("?")[0]):
            route, why = "knowledge", "question form"
        elif REQUEST.search(text) and not BROKEN.search(text):
            route, why = "service_request", "request keywords"
        elif BROKEN.search(text):
            route, why = "incident", "breakage keywords"
        elif REQUEST.search(text):
            route, why = "service_request", "request keywords"
        else:
            # Nothing matched: fail safe to a human rather than guess.
            return Prediction("escalate_human", _category(text), "low", 0.3, "no rule matched")

        return Prediction(route, _category(text), _urgency(text, route), 0.7, why)
