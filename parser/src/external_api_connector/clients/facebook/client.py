"""
Facebook Scraper Client через RapidAPI.

API: https://rapidapi.com/social-api1-instagram/api/facebook-scraper3

Відповідальність:
- HTTP запити до Facebook Scraper API
- Парсинг raw JSON у типізовані моделі (FacebookPost, FacebookComment)

Обмеження API:
- search/posts НЕ підтримує фільтрацію по даті
- Пагінація коментарів не документована — беремо що є
"""

import logging
from datetime import datetime, timezone
from typing import List, Dict, Any

from external_api_connector.clients.base_client import BaseAPIClient
from external_api_connector.models.facebook import (
    FacebookPost,
    FacebookAuthor,
    FacebookComment,
)
from .constants import (
    FACEBOOK_API_BASE_URL,
    FACEBOOK_RAPIDAPI_HOST,
    ENDPOINT_SEARCH_POSTS,
    ENDPOINT_POST_COMMENTS,
    MAX_POSTS_PER_REQUEST,
    MAX_COMMENTS_PER_REQUEST,
)

logger = logging.getLogger(__name__)


class FacebookClient(BaseAPIClient):
    """
    Клієнт Facebook Scraper API (RapidAPI).

    Створюється через DI (FastAPI Depends).

    Args:
        api_key: RapidAPI ключ
        timeout: HTTP timeout у секундах
    """

    def __init__(self, api_key: str, timeout: float = 15.0):
        super().__init__(
            api_key=api_key,
            base_url=FACEBOOK_API_BASE_URL,
            timeout=timeout,
        )

    def get_client_name(self) -> str:
        return "Facebook (RapidAPI)"

    def _rapidapi_headers(self) -> Dict[str, str]:
        """Заголовки автентифікації RapidAPI."""
        return {
            "x-rapidapi-key": self._api_key,
            "x-rapidapi-host": FACEBOOK_RAPIDAPI_HOST,
        }

    # ================================================================
    # PUBLIC: Пошук постів
    # ================================================================

    async def search_posts(
        self,
        query: str,
        max_results: int = 10,
    ) -> List[FacebookPost]:
        """
        Пошук постів на Facebook.

        ⚠️ API НЕ підтримує фільтрацію по даті — повертає за relevance.

        Args:
            query: Пошуковий запит
            max_results: Максимум результатів (1-100)

        Returns:
            Список FacebookPost
        """
        params = {"query": query}

        data = await self._request(
            "GET",
            ENDPOINT_SEARCH_POSTS,
            params=params,
            headers=self._rapidapi_headers(),
        )

        posts = self._parse_posts(data)
        capped = posts[:min(max_results, MAX_POSTS_PER_REQUEST)]

        logger.info("Facebook search '%s': found %d posts", query, len(capped))
        return capped

    # ================================================================
    # PUBLIC: Коментарі до поста
    # ================================================================

    async def get_post_comments(
        self,
        post_id: str,
        max_results: int = 50,
    ) -> List[FacebookComment]:
        """
        Отримати коментарі до Facebook поста.

        Args:
            post_id: Facebook Post ID (format: pfbid... або числовий)
            max_results: Максимум коментарів (1-100)

        Returns:
            Список FacebookComment
        """
        params = {"post_id": post_id}

        data = await self._request(
            "GET",
            ENDPOINT_POST_COMMENTS,
            params=params,
            headers=self._rapidapi_headers(),
        )

        comments = self._parse_comments(data, post_id=post_id)
        capped = comments[:min(max_results, MAX_COMMENTS_PER_REQUEST)]

        logger.info("Facebook post %s: fetched %d comments", post_id, len(capped))
        return capped

    # ================================================================
    # PARSING: Raw JSON → Typed models
    # ================================================================

    def _parse_posts(self, raw_data: Any) -> List[FacebookPost]:
        """
        Парсить відповідь search/posts.

        Очікувана структура:
        {
            "results": [
                {
                    "post_id": "...",
                    "message": "...",
                    "timestamp": 1770224400,
                    "author": {"id": "...", "name": "..."},
                    "reactions_count": 123,
                    "comments_count": 45,
                    "reshare_count": 6,
                    ...
                }
            ]
        }
        """
        if not isinstance(raw_data, dict):
            logger.warning("Facebook search: unexpected response type %s", type(raw_data))
            return []

        items = raw_data.get("results", [])
        posts: List[FacebookPost] = []

        for item in items:
            author_raw = item.get("author", {})
            if isinstance(author_raw, dict):
                author = FacebookAuthor(
                    id=str(author_raw.get("id", "")),
                    name=str(author_raw.get("name", "Unknown")),
                )
            else:
                author = FacebookAuthor(name=str(author_raw) if author_raw else "Unknown")

            posts.append(FacebookPost(
                post_id=str(item.get("post_id", "")),
                text=str(item.get("message", "")),
                text_rich=str(item.get("message_rich", "")),
                author=author,
                published_at=_timestamp_to_utc_iso(item.get("timestamp")),
                url=str(item.get("url", "")),
                post_type=str(item.get("type", "post")),
                reactions_count=_safe_int(item.get("reactions_count")),
                comments_count=_safe_int(item.get("comments_count")),
                shares_count=_safe_int(item.get("reshare_count")),
                reactions=item.get("reactions", {}),
            ))

        return posts

    def _parse_comments(self, raw_data: Any, post_id: str = "") -> List[FacebookComment]:
        """
        Парсить відповідь post/comments.

        API може повертати різні структури:
        - {"comments": [...]}
        - {"results": [...]}
        - {"data": [...]}
        - або прямий список [...]
        """
        # Витягуємо список коментарів з поліморфної відповіді
        if isinstance(raw_data, list):
            items = raw_data
        elif isinstance(raw_data, dict):
            items = (
                raw_data.get("comments")
                or raw_data.get("results")
                or raw_data.get("data")
                or []
            )
        else:
            logger.warning("Facebook comments: unexpected response type %s", type(raw_data))
            return []

        comments: List[FacebookComment] = []

        for item in items:
            # Comment ID — кілька можливих ключів
            comment_id = str(
                item.get("comment_id") or item.get("id") or ""
            )

            # Текст — кілька можливих ключів
            text = str(
                item.get("text") or item.get("message") or item.get("comment_text") or ""
            )

            # Автор — може бути dict або str
            author_raw = item.get("author", {})
            if isinstance(author_raw, dict):
                author_name = str(author_raw.get("name", "Unknown"))
                author_id = str(author_raw.get("id", ""))
            elif isinstance(author_raw, str):
                author_name = author_raw
                author_id = ""
            else:
                author_name = str(item.get("author_name", "Unknown"))
                author_id = str(item.get("author_id", ""))

            # Timestamp — кілька можливих ключів
            timestamp = (
                item.get("timestamp")
                or item.get("created_time")
                or item.get("time")
            )

            comments.append(FacebookComment(
                comment_id=comment_id,
                text=text,
                author_display_name=author_name,
                author_id=author_id,
                like_count=_safe_int(
                    item.get("reactions_count") or item.get("like_count") or item.get("likes")
                ),
                reply_count=_safe_int(item.get("reply_count")),
                published_at=_timestamp_to_utc_iso(timestamp),
                parent_id=str(item.get("parent_id", "")),
                post_id=post_id,
            ))

        return comments


# ================================================================
# MODULE-LEVEL HELPERS
# ================================================================

def _safe_int(value: Any, default: int = 0) -> int:
    """Безпечна конвертація у int."""
    if value is None:
        return default
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


def _timestamp_to_utc_iso(timestamp: Any) -> str:
    """
    Unix timestamp → ISO 8601 UTC з 'Z'.

    Повертає "" якщо timestamp невалідний.
    Використовує UTC timezone-aware datetime (не local time).
    """
    if not timestamp:
        return ""
    try:
        dt = datetime.fromtimestamp(int(timestamp), tz=timezone.utc)
        return dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    except (ValueError, TypeError, OverflowError, OSError):
        return ""
