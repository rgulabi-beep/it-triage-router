from __future__ import annotations
"""IT ticket triage router with an evals harness."""
from .schema import Prediction, ROUTES, CATEGORIES, URGENCIES  # noqa: F401


def get_router(name: str, model: str | None = None):
    """Factory used by the CLI and the eval runner."""
    if name == "rules":
        from .rules_router import RulesRouter
        return RulesRouter()
    if name == "llm":
        from .llm_router import LLMRouter, DEFAULT_MODEL
        return LLMRouter(model=model or DEFAULT_MODEL)
    if name == "hybrid":
        from .hybrid_router import HybridRouter
        from .llm_router import LLMRouter, DEFAULT_MODEL
        return HybridRouter(LLMRouter(model=model or DEFAULT_MODEL))
    raise ValueError(f"unknown router: {name}")
