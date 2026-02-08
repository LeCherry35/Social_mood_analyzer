from __future__ import annotations

import asyncio
import random
from typing import Awaitable, Callable, Iterable, TypeVar

import httpx

from collector_service.core.exceptions import ExternalAPIError

T = TypeVar("T")


def _is_transient_http(status_code: int) -> bool:
    # 429 + 5xx = transient
    return status_code == 429 or 500 <= status_code <= 599


def _extract_retry_after_seconds(headers: dict) -> float | None:
    ra = headers.get("Retry-After")
    if not ra:
        return None
    try:
        return float(ra)
    except Exception:
        return None


def retry_on_transient(
    *,
    max_attempts: int,
    backoff_base_ms: int,
    backoff_max_ms: int,
) -> Callable[[Callable[..., Awaitable[T]]], Callable[..., Awaitable[T]]]:
    """
    Retry wrapper for async calls.
    Retries on:
      - httpx.TimeoutException
      - httpx.TransportError
      - httpx.HTTPStatusError with 429/5xx
    Uses exponential backoff + jitter.
    Respects Retry-After for 429 if present.
    """

    def decorator(fn: Callable[..., Awaitable[T]]) -> Callable[..., Awaitable[T]]:
        async def wrapped(*args, **kwargs) -> T:
            attempt = 0
            last_exc: Exception | None = None

            while attempt < max_attempts:
                attempt += 1
                try:
                    return await fn(*args, **kwargs)
                except httpx.HTTPStatusError as e:
                    last_exc = e
                    status = e.response.status_code
                    if not _is_transient_http(status) or attempt >= max_attempts:
                        raise ExternalAPIError(f"HTTP error: {status}") from e

                    retry_after = _extract_retry_after_seconds(dict(e.response.headers))
                    await _sleep_backoff(attempt, backoff_base_ms, backoff_max_ms, retry_after)
                except (httpx.TimeoutException, httpx.TransportError) as e:
                    last_exc = e
                    if attempt >= max_attempts:
                        raise ExternalAPIError(f"Transport/timeout error after retries: {e}") from e
                    await _sleep_backoff(attempt, backoff_base_ms, backoff_max_ms, None)
                except Exception as e:
                    # unknown exception -> no retry
                    raise

            raise ExternalAPIError(f"Retry attempts exhausted: {last_exc}") from last_exc

        return wrapped

    return decorator


async def _sleep_backoff(attempt: int, base_ms: int, max_ms: int, retry_after_seconds: float | None) -> None:
    if retry_after_seconds is not None:
        await asyncio.sleep(max(0.0, retry_after_seconds))
        return

    exp = base_ms * (2 ** (attempt - 1))
    jitter = random.randint(0, base_ms)
    delay_ms = min(max_ms, exp + jitter)
    await asyncio.sleep(delay_ms / 1000.0)
