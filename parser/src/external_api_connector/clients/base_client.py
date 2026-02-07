"""
Базовий HTTP клієнт для всіх зовнішніх API.

Відповідальність:
- Уніфікований HTTP transport (httpx.AsyncClient)
- Класифікація помилок (quota, not_found, transient)
- Retry для transient помилок (5xx, timeout)
- Structured logging

Принцип: клієнт НЕ знає про бізнес-логіку. Він робить запити і класифікує відповіді.
"""

import asyncio
import logging
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any

import httpx

from external_api_connector.core.exceptions import (
    APIClientError,
    APIQuotaExceededError,
    APINotFoundError,
)

logger = logging.getLogger(__name__)


# Коди, які варто retry (сервер тимчасово недоступний)
_RETRIABLE_STATUS_CODES = {500, 502, 503, 429}

# Максимальна кількість retry з exponential backoff
_MAX_RETRIES = 3
_RETRY_BASE_DELAY = 1.0  # секунди


class BaseAPIClient(ABC):
    """
    Абстрактний HTTP клієнт.

    Субкласи реалізують:
        - get_client_name() — для логів
        - специфічні методи API
    """

    def __init__(
        self,
        api_key: str,
        base_url: str,
        timeout: float = 15.0,
    ):
        if not api_key:
            raise APIClientError(
                f"{self.__class__.__name__}: API key is required",
                status_code=None,
            )
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout

    @abstractmethod
    def get_client_name(self) -> str:
        """Назва клієнта для логування."""
        ...

    # ================================================================
    # HTTP TRANSPORT
    # ================================================================

    async def _request(
        self,
        method: str,
        path: str,
        *,
        params: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        retries: int = _MAX_RETRIES,
    ) -> Dict[str, Any]:
        """
        HTTP запит із retry для transient помилок.

        Args:
            method: GET | POST | ...
            path: Відносний шлях (буде додано до base_url)
            params: Query string параметри
            json_data: JSON body
            headers: Додаткові заголовки
            retries: Кількість retry спроб

        Returns:
            Parsed JSON response

        Raises:
            APIQuotaExceededError: 403 + quotaExceeded
            APINotFoundError: 404 або 403 + commentsDisabled
            APIClientError: Всі інші помилки
        """
        url = f"{self._base_url}/{path.lstrip('/')}" if path else self._base_url
        last_error: Optional[Exception] = None

        for attempt in range(retries + 1):
            try:
                async with httpx.AsyncClient(timeout=self._timeout) as client:
                    response = await client.request(
                        method=method,
                        url=url,
                        params=params,
                        headers=headers,
                        json=json_data,
                    )
                    response.raise_for_status()
                    return response.json()

            except httpx.HTTPStatusError as exc:
                status = exc.response.status_code
                body = self._safe_parse_json(exc.response)

                classified = self._classify_error(status, body)
                if classified:
                    raise classified

                # Retriable?
                if status in _RETRIABLE_STATUS_CODES and attempt < retries:
                    delay = _RETRY_BASE_DELAY * (2 ** attempt)
                    logger.warning(
                        "%s: %d on %s %s, retry %d/%d in %.1fs",
                        self.get_client_name(), status, method, url,
                        attempt + 1, retries, delay,
                    )
                    last_error = exc
                    await asyncio.sleep(delay)
                    continue

                raise APIClientError(
                    message=f"{self.get_client_name()} HTTP {status}: {exc.response.text[:500]}",
                    status_code=status,
                    response=body,
                )

            except httpx.TimeoutException as exc:
                if attempt < retries:
                    delay = _RETRY_BASE_DELAY * (2 ** attempt)
                    logger.warning(
                        "%s: timeout on %s %s, retry %d/%d in %.1fs",
                        self.get_client_name(), method, url,
                        attempt + 1, retries, delay,
                    )
                    last_error = exc
                    await asyncio.sleep(delay)
                    continue

                raise APIClientError(
                    message=f"{self.get_client_name()} timeout after {self._timeout}s on {method} {url}"
                )

            except httpx.RequestError as exc:
                raise APIClientError(
                    message=f"{self.get_client_name()} request error: {exc}"
                )

        # Safety net — не повинні дістатись
        raise APIClientError(
            message=f"{self.get_client_name()} failed after {retries} retries",
            details={"last_error": str(last_error)} if last_error else None,
        )

    # ================================================================
    # ERROR CLASSIFICATION
    # ================================================================

    def _classify_error(
        self, status: int, body: Optional[Dict]
    ) -> Optional[APIClientError]:
        """
        Класифікує HTTP помилку у специфічний Exception.
        Повертає None якщо помилка не класифікована (можливо retriable).
        """
        if status == 404:
            return APINotFoundError(
                message=f"{self.get_client_name()}: resource not found",
                status_code=404,
                response=body,
            )

        if status == 403 and body:
            reason = self._extract_error_reason(body)
            if reason == "quotaExceeded":
                return APIQuotaExceededError(
                    message=f"{self.get_client_name()}: API quota exceeded",
                    status_code=403,
                    response=body,
                )
            if reason in ("commentsDisabled", "forbidden"):
                return APINotFoundError(
                    message=f"{self.get_client_name()}: access denied ({reason})",
                    status_code=403,
                    response=body,
                )

        return None

    # ================================================================
    # HELPERS
    # ================================================================

    @staticmethod
    def _extract_error_reason(body: Dict) -> str:
        """Витягує reason з Google API error response."""
        try:
            errors = body.get("error", {}).get("errors", [])
            if errors:
                return errors[0].get("reason", "")
        except (AttributeError, IndexError, TypeError):
            pass
        return ""

    @staticmethod
    def _safe_parse_json(response: httpx.Response) -> Optional[Dict]:
        """Безпечний парсинг JSON з response."""
        try:
            if response.content:
                return response.json()
        except Exception:
            pass
        return None
