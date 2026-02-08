from __future__ import annotations

import asyncio
import json
import random
from typing import Any

import structlog
from anthropic import AsyncAnthropic

from collector_service.core.config import Settings
from collector_service.core.exceptions import ValidationServiceError
from collector_service.models.domain import CandidateItem, ScoredItem

log = structlog.get_logger()

# JSON Schema for structured output via tool_use
_SCORE_TOOL = {
    "name": "submit_scores",
    "description": "Submit relevance scores for each candidate item.",
    "input_schema": {
        "type": "object",
        "properties": {
            "scores": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "item_id": {
                            "type": "string",
                            "description": "The item_id of the candidate.",
                        },
                        "score": {
                            "type": "number",
                            "description": "Relevance score from 0.0 to 1.0.",
                        },
                    },
                    "required": ["item_id", "score"],
                },
            },
        },
        "required": ["scores"],
    },
}


def _is_rate_limit_exc(e: Exception) -> bool:
    name = e.__class__.__name__.lower()
    status = getattr(e, "status_code", None)
    if status == 429:
        return True
    if "ratelimit" in name or "rate_limit" in name:
        return True
    if "429" in str(e):
        return True
    return False


async def _sleep_backoff(attempt: int, base_ms: int, max_ms: int) -> None:
    exp = base_ms * (2 ** (attempt - 1))
    jitter = random.randint(0, base_ms)
    delay_ms = min(max_ms, exp + jitter)
    await asyncio.sleep(delay_ms / 1000.0)


def _chunks(seq: list, n: int) -> list[list]:
    return [seq[i : i + n] for i in range(0, len(seq), n)]


class AnthropicValidatorClient:
    """
    Validates candidate items relevance to query.
    Uses structured output (tool_use) to guarantee valid JSON responses.
    - Batched: <= settings.validator_batch_size (default 20)
    - Retry on 429 with exponential backoff
    - Any full failure => raise ValidationServiceError
    """

    def __init__(self, *, settings: Settings):
        self._s = settings
        if not self._s.anthropic_api_key:
            raise ValidationServiceError("ANTHROPIC_API_KEY is empty")
        self._client = AsyncAnthropic(api_key=self._s.anthropic_api_key)

    async def validate_candidates(
        self,
        *,
        query: str,
        items: list[CandidateItem],
        threshold: float,
    ) -> list[ScoredItem]:
        if not items:
            return []

        bs = max(1, min(self._s.validator_batch_size, 20))
        batches = _chunks(items, bs)
        out: list[ScoredItem] = []

        for b in batches:
            scored = await self.validate_batch(query=query, items=b)
            out.extend([s for s in scored if s.score >= threshold])

        return out

    async def validate_batch(self, *, query: str, items: list[CandidateItem]) -> list[ScoredItem]:
        if len(items) > 20:
            raise ValueError("Anthropic batch must be <= 20 items")

        system = (
            "You are a relevance scorer. For each video, assess how relevant it is "
            "to the query based on its title, description, and tags.\n\n"
            "Score calibration guide:\n"
            "  0.85-1.0 = directly about the query topic (core subject match)\n"
            "  0.60-0.84 = related/adjacent topic (discusses the theme indirectly)\n"
            "  0.30-0.59 = mentions keywords but different context\n"
            "  0.00-0.29 = completely unrelated\n\n"
            "Use the submit_scores tool to return your scores."
        )

        payload_items = []
        for it in items:
            entry: dict = {
                "item_id": it.item_id,
                "title": it.title,
                "source": it.source,
            }
            if it.description:
                entry["description"] = it.description[:500]
            if it.tags:
                entry["tags"] = list(it.tags[:20])
            payload_items.append(entry)

        user = (
            f"Query:\n{query}\n\n"
            f"Items:\n{json.dumps(payload_items, ensure_ascii=False)}\n\n"
            "Score each item for relevance to the query."
        )

        attempts = self._s.retry_max_attempts
        for attempt in range(1, attempts + 1):
            try:
                resp = await self._client.messages.create(
                    model=self._s.anthropic_model,
                    max_tokens=self._s.anthropic_max_tokens,
                    temperature=self._s.anthropic_temperature,
                    system=system,
                    messages=[{"role": "user", "content": user}],
                    tools=[_SCORE_TOOL],
                    tool_choice={"type": "tool", "name": "submit_scores"},
                    timeout=self._s.anthropic_timeout_sec,
                )

                rows = self._extract_tool_input(resp)
                return self._to_scored(items, rows)

            except Exception as e:
                if _is_rate_limit_exc(e) and attempt < attempts:
                    log.warning("anthropic_429_retry", attempt=attempt, batch_size=len(items))
                    await _sleep_backoff(attempt, self._s.retry_backoff_base_ms, self._s.retry_backoff_max_ms)
                    continue

                raise ValidationServiceError(f"Anthropic validator failed: {e}") from e

        raise ValidationServiceError("Anthropic validator retry attempts exhausted")

    @staticmethod
    def _extract_tool_input(resp) -> list[dict[str, Any]]:
        """Extract the scores array from the tool_use content block."""
        blocks = getattr(resp, "content", None)
        if not blocks:
            raise ValidationServiceError("Anthropic returned empty response")
        for b in blocks:
            if getattr(b, "type", None) == "tool_use" and getattr(b, "name", None) == "submit_scores":
                data = b.input
                if isinstance(data, dict) and isinstance(data.get("scores"), list):
                    return data["scores"]
                raise ValidationServiceError(
                    f"Unexpected tool input structure: {str(data)[:200]}"
                )
        raise ValidationServiceError("No tool_use block found in Anthropic response")

    @staticmethod
    def _to_scored(items: list[CandidateItem], rows: list[dict[str, Any]]) -> list[ScoredItem]:
        idx = {it.item_id: it for it in items}
        out: list[ScoredItem] = []
        for r in rows:
            if not isinstance(r, dict):
                continue
            item_id = r.get("item_id")
            score = r.get("score")
            if item_id not in idx:
                continue
            try:
                s = float(score)
            except Exception:
                continue
            s = max(0.0, min(1.0, s))
            out.append(ScoredItem(candidate=idx[item_id], score=s))
        return out

    async def aclose(self) -> None:
        return None
