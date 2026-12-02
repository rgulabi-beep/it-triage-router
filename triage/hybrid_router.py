"""Hybrid: deterministic guardrails first, then the LLM, then a confidence floor.

This is the design recommended in DECISIONS.md: the model handles the long
tail of phrasing, and the rules own the cases where a mistake is expensive.
"""
from __future__ import annotations

from . import guardrails
from .llm_router import LLMRouter
from .schema import Prediction


class HybridRouter:
    def __init__(self, llm: LLMRouter | None = None, confidence_floor: float = 0.6):
        self.llm = llm or LLMRouter()
        self.confidence_floor = confidence_floor
        self.name = f"hybrid:{self.llm.model}"

    def route(self, text: str) -> Prediction:
        hit = guardrails.check(text)
        if hit:
            rule, category, urgency = hit
            return Prediction("escalate_human", category, urgency, 1.0, f"guardrail:{rule}")

        pred = self.llm.route(text)
        if pred.route != "escalate_human" and pred.confidence < self.confidence_floor:
            pred.meta["original_route"] = pred.route
            pred.route = "escalate_human"
            pred.rationale = f"low confidence ({pred.confidence:.2f}) -> human"
        return pred
