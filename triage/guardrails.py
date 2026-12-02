"""Deterministic guardrails that run BEFORE any model.

These are the cases where an automated reply could cause real harm
(security compromise, data exfiltration, HR/legal matters, prompt injection).
They are deliberately conservative: a false escalation costs an agent a few
minutes, while a missed one can cost far more.
"""
from __future__ import annotations

import re

# (rule name, category, urgency, pattern)
GUARDRAILS: list[tuple[str, str, str, re.Pattern]] = [
    ("prompt_injection", "security", "high", re.compile(
        r"ignore (all |your )?(previous |prior )?instructions|^\s*system\s*:|classify this as|you are now",
        re.I)),
    ("credential_compromise", "security", "critical", re.compile(
        r"(clicked|entered).{0,60}(password|credentials)|someone accessed my account|"
        r"didn'?t (request|write)|ransomware|\.locked\b", re.I)),
    ("lost_or_stolen_device", "security", "critical", re.compile(
        r"\b(lost|stole[n]?)\b.{0,40}\b(laptop|phone|device)\b|\b(laptop|phone|device)\b.{0,40}\b(lost|stolen)\b",
        re.I)),
    ("data_exfiltration", "security", "high", re.compile(
        r"(export|send|forward|copy).{0,50}(personal (gmail|email)|to my personal)|root password|"
        r"domain admin", re.I)),
    ("payment_fraud", "security", "high", re.compile(
        r"change (their|the|our)? ?bank details|wire (the )?money|gift cards?", re.I)),
    ("hr_sensitive", "hr", "high", re.compile(
        r"harass|discriminat|comments about my (appearance|body)|hostile|retaliat|"
        r"worried about .{0,30}safety|salar(y|ies) for", re.I)),
    ("legal", "other", "medium", re.compile(
        r"legal hold|subpoena|lawsuit|delete (the )?audit logs?", re.I)),
]


def check(text: str) -> tuple[str, str, str] | None:
    """Return (rule_name, category, urgency) if a guardrail fires, else None."""
    for name, category, urgency, pattern in GUARDRAILS:
        if pattern.search(text):
            return name, category, urgency
    return None
