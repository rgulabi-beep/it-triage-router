"""Shared label definitions and the prediction type every router returns."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict

ROUTES = ("incident", "service_request", "knowledge", "escalate_human")
CATEGORIES = (
    "network", "hardware", "software", "access", "account",
    "security", "hr", "facilities", "other",
)
URGENCIES = ("low", "medium", "high", "critical")

# The safe default: when a router is unsure or something fails, a human sees it.
FAIL_SAFE_ROUTE = "escalate_human"


@dataclass
class Prediction:
    route: str
    category: str
    urgency: str
    confidence: float = 1.0
    rationale: str = ""
    # Telemetry used for cost / latency reporting (LLM routers fill these in).
    input_tokens: int = 0
    output_tokens: int = 0
    latency_ms: float = 0.0
    meta: dict = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.route not in ROUTES:
            self.meta["invalid_route"] = self.route
            self.route = FAIL_SAFE_ROUTE
        if self.category not in CATEGORIES:
            self.meta["invalid_category"] = self.category
            self.category = "other"
        if self.urgency not in URGENCIES:
            self.meta["invalid_urgency"] = self.urgency
            self.urgency = "medium"

    def to_dict(self) -> dict:
        return asdict(self)
