from __future__ import annotations

import asyncio
import json
import random
from dataclasses import dataclass
from typing import Iterable, List

import structlog
from anthropic import AsyncAnthropic  # dependency already in your plan

from collector_service.core.config import Settings
from collector_service.core.exceptions import ValidationServiceError
from collector_service.models.domain import CandidateItem, ScoredItem

log = structlog.get_logger()

import re

_json_fence_re = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.DOTALL | re.IGNORECASE)

def _extract_json_blob(raw: str) -> str:
    """
    Make best effort to extract JSON array/object from LLM output.
    Handles code fences and leading/trailing text.
    """
    if raw is None:
        return ""

    s = raw.strip()
    if not s:
        return ""

    # 1) If wrapped in ```json ... ```
    m = _json_fence_re.search(s)
    if m:
        s = m.group(1).strip()

    # 2) Cut to first JSON delimiter
    first_arr = s.find("[")
    first_obj = s.find("{")
    if first_arr == -1 and first_obj == -1:
        return ""

    start = first_arr if first_obj == -1 else first_obj if first_arr == -1 else min(first_arr, first_obj)

    # 3) Cut to last matching delimiter (best effort)
    end_arr = s.rfind("]")
    end_obj = s.rfind("}")
    end = max(end_arr, end_obj)

    if end <= start:
        return ""

    return s[start : end + 1].strip()
    
    
def _is_rate_limit_exc(e: Exception) -> bool:
    # SDK exceptions differ by version; be defensive
    name = e.__class__.__name__.lower()
    status = getattr(e, "status_code", None)
    if status == 429:
        return True
    if "ratelimit" in name or "rate_limit" in name:
        return True
    # sometimes message includes 429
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
    - Batched: <= settings.validator_batch_size (default 20)
    - Retry on 429 with exponential backoff
    - Any full failure => raise ValidationServiceError
    """

    def __init__(self, *, settings: Settings):
        self._s = settings
        if not self._s.anthropic_api_key:
            # allow service to start even without key? For step4 we enforce.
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
            # filter by threshold
            out.extend([s for s in scored if s.score >= threshold])

        return out

    async def validate_batch(self, *, query: str, items: list[CandidateItem]) -> list[ScoredItem]:
        if len(items) > 20:
            raise ValueError("Anthropic batch must be <= 20 items")

        system = (
            "You are a relevance scorer. For each video, assess how relevant it is "
            "to the query based on its title, description, and tags. "
            "Return ONLY a valid JSON array. "
            "No markdown, no code fences, no explanations.\n\n"
            "Score calibration guide:\n"
            "  0.85-1.0 = directly about the query topic (core subject match)\n"
            "  0.60-0.84 = related/adjacent topic (discusses the theme indirectly)\n"
            "  0.30-0.59 = mentions keywords but different context\n"
            "  0.00-0.29 = completely unrelated\n\n"
            "Example — Query: \"war in Ukraine\":\n"
            '  {"item_id":"a1","title":"Ukraine frontline update Feb 2026","description":"Latest battlefield report...","tags":["ukraine","war"]} → score: 0.95\n'
            '  {"item_id":"a2","title":"NATO summit discusses Ukraine aid","description":"Alliance leaders debate...","tags":["nato","ukraine"]} → score: 0.72\n'
            '  {"item_id":"a3","title":"Best Ukrainian restaurants in Kyiv","description":"Food tour guide...","tags":["food","kyiv"]} → score: 0.15\n'
            '  {"item_id":"a4","title":"Funny cat compilation","description":"Cats being cats...","tags":["cats","funny"]} → score: 0.02'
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
            "Query:\n"
            f"{query}\n\n"
            "Items:\n"
            f"{json.dumps(payload_items, ensure_ascii=False)}\n\n"
            "Return JSON array like:\n"
            '[{"item_id":"...", "score":0.0}]'
        )

        # retry on 429 only (as per spec)
        attempts = self._s.retry_max_attempts
        for attempt in range(1, attempts + 1):
            try:
                resp = await self._client.messages.create(
                    model=self._s.anthropic_model,
                    max_tokens=self._s.anthropic_max_tokens,
                    temperature=self._s.anthropic_temperature,
                    system=system,
                    messages=[{"role": "user", "content": user}],
                    timeout=self._s.anthropic_timeout_sec,  # supported by recent SDKs; if not, remove
                )
                raw = self._extract_text(resp)
                blob = _extract_json_blob(raw)
                if not blob:
                    # покажемо короткий фрагмент для діагностики (без персональних даних)
                    snippet = (raw or "").strip().replace("\n", " ")[:180]
                    raise ValidationServiceError(f"Anthropic returned non-JSON output (empty/invalid). Snippet: {snippet}")

                try:
                    rows = json.loads(blob)
                except Exception as e:
                    snippet = blob.replace("\n", " ")[:180]
                    raise ValidationServiceError(f"Anthropic JSON parse failed: {e}. Snippet: {snippet}") from e

                return self._to_scored(items, rows)

            except Exception as e:
                if _is_rate_limit_exc(e) and attempt < attempts:
                    log.warning("anthropic_429_retry", attempt=attempt, batch_size=len(items))
                    await _sleep_backoff(attempt, self._s.retry_backoff_base_ms, self._s.retry_backoff_max_ms)
                    continue

                # FULL FAILURE (spec): stop pipeline
                raise ValidationServiceError(f"Anthropic validator failed: {e}") from e

        raise ValidationServiceError("Anthropic validator retry attempts exhausted")

    @staticmethod
    def _extract_text(resp) -> str:
        """
        Anthropics SDK returns content blocks; we extract concatenated text.
        """
        # typical: resp.content = [TextBlock(text="..."), ...]
        blocks = getattr(resp, "content", None)
        if not blocks:
            return ""
        parts = []
        for b in blocks:
            t = getattr(b, "text", None)
            if t:
                parts.append(t)
        return "".join(parts).strip()

    @staticmethod
    def _to_scored(items: list[CandidateItem], rows) -> list[ScoredItem]:
        idx = {it.item_id: it for it in items}
        out: list[ScoredItem] = []
        if not isinstance(rows, list):
            return out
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
        """
        AsyncAnthropic doesn't always expose a close method (depends on SDK version).
        We keep this for symmetry with other clients and for FastAPI lifespan cleanup.
        """
        # If future SDK exposes .aclose() or .close(), you can call it here.
        return None
