from __future__ import annotations

from typing import Any, Optional

import httpx
import structlog

from collector_service.core.config import Settings
from collector_service.core.exceptions import ExternalAPIError
from collector_service.core.resilience import retry_on_transient

log = structlog.get_logger()


class BaseHTTPClient:
    def __init__(self, *, settings: Settings, timeout_sec: int):
        self._s = settings
        self._timeout = httpx.Timeout(timeout_sec)
        self._client = httpx.AsyncClient(timeout=self._timeout)

    async def aclose(self) -> None:
        await self._client.aclose()

    def _retry(self):
        return retry_on_transient(
            max_attempts=self._s.retry_max_attempts,
            backoff_base_ms=self._s.retry_backoff_base_ms,
            backoff_max_ms=self._s.retry_backoff_max_ms,
        )

    async def _get_json(self, url: str, *, params: Optional[dict] = None) -> dict[str, Any]:
        """
        GET -> JSON with good error visibility.
        Raises ExternalAPIError with response body snippet on non-2xx or invalid JSON.
        """
        try:
            r = await self._client.get(url, params=params)
            r.raise_for_status()
            try:
                return r.json()
            except ValueError as e:
                body = (r.text or "")[:800].replace("\n", " ")
                raise ExternalAPIError(f"Invalid JSON from url={url}. Body: {body}") from e

        except httpx.HTTPStatusError as e:
            body = (e.response.text or "")[:800].replace("\n", " ")
            raise ExternalAPIError(
                f"YouTube HTTP {e.response.status_code} url={e.request.url}. Body: {body}"
            ) from e

        except httpx.RequestError as e:
            # network/timeout/DNS/etc.
            raise ExternalAPIError(f"Request error url={url}: {e}") from e
