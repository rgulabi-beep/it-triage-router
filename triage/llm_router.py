"""LLM router (Anthropic API). Needs ANTHROPIC_API_KEY in the environment."""
from __future__ import annotations

import json
import os
import re
import time

from .prompts import PROMPT_VERSION, SYSTEM_PROMPT, user_message
from .schema import FAIL_SAFE_ROUTE, Prediction

DEFAULT_MODEL = os.environ.get("TRIAGE_MODEL", "claude-haiku-5-5")


def parse_response(raw: str) -> dict:
    """Pull the first JSON object out of a model reply. Raises ValueError if none."""
    match = re.search(r"\{.*\}", raw, re.S)
    if not match:
        raise ValueError("no JSON object in response")
    return json.loads(match.group(0))


class LLMRouter:
    def __init__(self, model: str = DEFAULT_MODEL, client=None, max_retries: int = 2):
        self.model = model
        self.name = f"llm:{model}"
        self.max_retries = max_retries
        if client is None:
            try:
                import anthropic  # imported lazily so the rules baseline runs without it
            except ImportError as exc:  # pragma: no cover
                raise SystemExit("pip install anthropic  (needed for the LLM router)") from exc
            client = anthropic.Anthropic()
        self.client = client

    def route(self, text: str) -> Prediction:
        start = time.perf_counter()
        last_error = ""
        for _ in range(self.max_retries + 1):
            try:
                resp = self.client.messages.create(
                    model=self.model,
                    max_tokens=200,
                    system=SYSTEM_PROMPT,
                    messages=[{"role": "user", "content": user_message(text)}],
                )
                raw = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
                data = parse_response(raw)
                return Prediction(
                    route=data.get("route", FAIL_SAFE_ROUTE),
                    category=data.get("category", "other"),
                    urgency=data.get("urgency", "medium"),
                    confidence=float(data.get("confidence", 0.5)),
                    rationale=str(data.get("rationale", ""))[:200],
                    input_tokens=resp.usage.input_tokens,
                    output_tokens=resp.usage.output_tokens,
                    latency_ms=(time.perf_counter() - start) * 1000,
                    meta={"prompt_version": PROMPT_VERSION},
                )
            except Exception as exc:  # noqa: BLE001 - any failure must fail safe
                last_error = f"{type(exc).__name__}: {exc}"
        # Fail safe: a model or parsing failure never auto-handles a ticket.
        return Prediction(
            FAIL_SAFE_ROUTE, "other", "medium", 0.0, "model error - fail safe",
            latency_ms=(time.perf_counter() - start) * 1000,
            meta={"error": last_error, "prompt_version": PROMPT_VERSION},
        )
