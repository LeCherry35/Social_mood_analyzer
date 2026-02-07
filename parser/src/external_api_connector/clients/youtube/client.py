"""
YouTube Data API v3 Client.

Відповідальність:
- HTTP запити до YouTube API (search, commentThreads, comments)
- Повна пагінація (всі сторінки threads + всі replies)
- Парсинг raw JSON у типізовані моделі

НЕ відповідальний за:
- Трансформацію у MessageEnvelope (це transformers.py)
- Бізнес-логіку агрегації (це youtube_aggregator.py)
"""

import logging
from typing import Optional, List, Dict, Any

from external_api_connector.clients.base_client import BaseAPIClient
from external_api_connector.core.exceptions import APIClientError, APINotFoundError
from external_api_connector.models.youtube import (
    YouTubeVideoItem,
    YouTubeComment,
    YouTubeCommentThread,
)
from .constants import (
    YOUTUBE_API_BASE_URL,
    MAX_SEARCH_RESULTS,
    MAX_COMMENT_THREADS_PER_PAGE,
    MAX_REPLIES_PER_PAGE,
    MAX_PAGES_COMMENT_THREADS,
    MAX_PAGES_REPLIES,
    ENDPOINT_SEARCH,
    ENDPOINT_COMMENT_THREADS,
    ENDPOINT_COMMENTS,
)

logger = logging.getLogger(__name__)


class YouTubeClient(BaseAPIClient):
    """
    Клієнт YouTube Data API v3.

    Створюється через DI (FastAPI Depends), не через прямий виклик.
    """

    def __init__(self, api_key: str, timeout: float = 15.0):
        super().__init__(
            api_key=api_key,
            base_url=YOUTUBE_API_BASE_URL,
            timeout=timeout,
        )

    def get_client_name(self) -> str:
        return "YouTube"

    # ================================================================
    # PUBLIC: Пошук відео
    # ================================================================

    async def search_videos(
        self,
        query: str,
        max_results: int = 5,
        order: str = "relevance",
        published_after: Optional[str] = None,
        published_before: Optional[str] = None,
    ) -> List[YouTubeVideoItem]:
        """
        Пошук відео за текстовим запитом.

        Args:
            query: Пошуковий запит
            max_results: Кількість результатів (1-50)
            order: relevance | date | viewCount | rating | title
            published_after: ISO 8601 UTC з 'Z'
            published_before: ISO 8601 UTC з 'Z'

        Returns:
            Список YouTubeVideoItem
        """
        params: Dict[str, Any] = {
            "part": "snippet",
            "q": query,
            "type": "video",
            "maxResults": min(max_results, MAX_SEARCH_RESULTS),
            "order": order,
            "key": self._api_key,
        }
        if published_after:
            params["publishedAfter"] = published_after
        if published_before:
            params["publishedBefore"] = published_before

        data = await self._request("GET", ENDPOINT_SEARCH, params=params)

        results = []
        for item in data.get("items", []):
            _id = item.get("id", {})
            snippet = item.get("snippet", {})
            results.append(YouTubeVideoItem(
                video_id=_id.get("videoId", ""),
                title=snippet.get("title", ""),
                description=snippet.get("description", ""),
                published_at=snippet.get("publishedAt", ""),
                channel_title=snippet.get("channelTitle", ""),
                channel_id=snippet.get("channelId", ""),
                thumbnails=snippet.get("thumbnails", {}),
            ))

        logger.info("YouTube search '%s': found %d videos", query, len(results))
        return results

    # ================================================================
    # PUBLIC: Отримання ВСІХ comment threads (з пагінацією)
    # ================================================================

    async def fetch_all_comment_threads(
        self,
        video_id: str,
        max_threads: int = 100,
        order: str = "time",
        fetch_all_replies: bool = True,
    ) -> List[YouTubeCommentThread]:
        """
        Отримує ВСІ comment threads для відео з повною пагінацією.

        Args:
            video_id: YouTube Video ID
            max_threads: Максимум threads для збору (safety cap)
            order: time | relevance
            fetch_all_replies: Якщо True — довантажує replies через comments.list
                               коли inline replies < totalReplyCount

        Returns:
            Список YouTubeCommentThread з повними replies
        """
        threads: List[YouTubeCommentThread] = []
        page_token: Optional[str] = None
        pages_fetched = 0

        while len(threads) < max_threads:
            remaining = max_threads - len(threads)
            page_size = min(remaining, MAX_COMMENT_THREADS_PER_PAGE)

            try:
                data = await self._fetch_comment_threads_page(
                    video_id=video_id,
                    max_results=page_size,
                    order=order,
                    page_token=page_token,
                )
            except APINotFoundError:
                logger.warning("Comments disabled or video not found: %s", video_id)
                break

            pages_fetched += 1
            page_threads = self._parse_comment_threads(data, video_id)
            threads.extend(page_threads)

            page_token = data.get("nextPageToken")
            if not page_token:
                break

            if pages_fetched >= MAX_PAGES_COMMENT_THREADS:
                logger.warning(
                    "Max pages (%d) for video %s, collected %d threads",
                    MAX_PAGES_COMMENT_THREADS, video_id, len(threads),
                )
                break

        # Довантажуємо replies де потрібно
        if fetch_all_replies:
            for thread in threads:
                if thread.has_more_replies:
                    try:
                        all_replies = await self._fetch_all_replies(
                            parent_id=thread.thread_id,
                            video_id=video_id,
                        )
                        thread.replies = all_replies
                        thread.has_more_replies = False
                    except APIClientError as exc:
                        logger.warning(
                            "Failed to fetch replies for thread %s: %s",
                            thread.thread_id, exc.message,
                        )

        logger.info(
            "Video %s: %d threads, %d total replies across %d pages",
            video_id,
            len(threads),
            sum(len(t.replies) for t in threads),
            pages_fetched,
        )
        return threads

    # ================================================================
    # PRIVATE: Одна сторінка commentThreads
    # ================================================================

    async def _fetch_comment_threads_page(
        self,
        video_id: str,
        max_results: int = 20,
        order: str = "time",
        page_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Один запит до commentThreads.list."""
        params: Dict[str, Any] = {
            "part": "snippet,replies",
            "videoId": video_id,
            "key": self._api_key,
            "maxResults": min(max_results, MAX_COMMENT_THREADS_PER_PAGE),
            "textFormat": "plainText",
            "order": order,
        }
        if page_token:
            params["pageToken"] = page_token

        return await self._request("GET", ENDPOINT_COMMENT_THREADS, params=params)

    # ================================================================
    # PRIVATE: ВСІ replies для одного thread (через comments.list)
    # ================================================================

    async def _fetch_all_replies(
        self,
        parent_id: str,
        video_id: str,
    ) -> List[YouTubeComment]:
        """
        Отримує ВСІ replies для top-level коментаря через comments.list.
        Використовується коли inline replies (<=5) < totalReplyCount.
        """
        replies: List[YouTubeComment] = []
        page_token: Optional[str] = None
        pages_fetched = 0

        while True:
            params: Dict[str, Any] = {
                "part": "snippet",
                "parentId": parent_id,
                "key": self._api_key,
                "maxResults": MAX_REPLIES_PER_PAGE,
                "textFormat": "plainText",
            }
            if page_token:
                params["pageToken"] = page_token

            data = await self._request("GET", ENDPOINT_COMMENTS, params=params)
            pages_fetched += 1

            for item in data.get("items", []):
                snippet = item.get("snippet", {})
                replies.append(self._parse_single_comment(
                    comment_id=item.get("id", ""),
                    snippet=snippet,
                    video_id=video_id,
                    parent_id=parent_id,
                ))

            page_token = data.get("nextPageToken")
            if not page_token:
                break

            if pages_fetched >= MAX_PAGES_REPLIES:
                logger.warning(
                    "Max reply pages (%d) for thread %s",
                    MAX_PAGES_REPLIES, parent_id,
                )
                break

        return replies

    # ================================================================
    # PARSING: Raw JSON → Typed models
    # ================================================================

    def _parse_comment_threads(
        self, data: Dict[str, Any], video_id: str
    ) -> List[YouTubeCommentThread]:
        """Парсить одну сторінку commentThreads.list у список моделей."""
        threads = []

        for item in data.get("items", []):
            snippet = item.get("snippet", {})
            top_level = snippet.get("topLevelComment", {})
            top_snippet = top_level.get("snippet", {})
            total_reply_count = snippet.get("totalReplyCount", 0)

            top_comment = self._parse_single_comment(
                comment_id=top_level.get("id", ""),
                snippet=top_snippet,
                video_id=video_id,
                parent_id="",
            )

            # Inline replies (YouTube повертає <=5)
            inline_replies = []
            replies_data = item.get("replies", {}).get("comments", [])
            for reply_item in replies_data:
                reply_snippet = reply_item.get("snippet", {})
                inline_replies.append(self._parse_single_comment(
                    comment_id=reply_item.get("id", ""),
                    snippet=reply_snippet,
                    video_id=video_id,
                    parent_id=top_level.get("id", ""),
                ))

            has_more = total_reply_count > len(inline_replies)

            threads.append(YouTubeCommentThread(
                thread_id=item.get("id", ""),
                top_comment=top_comment,
                total_reply_count=total_reply_count,
                replies=inline_replies,
                has_more_replies=has_more,
            ))

        return threads

    @staticmethod
    def _parse_single_comment(
        comment_id: str,
        snippet: Dict[str, Any],
        video_id: str,
        parent_id: str,
    ) -> YouTubeComment:
        """Парсить один коментар (top-level або reply) з snippet."""
        author_channel_id_raw = snippet.get("authorChannelId")
        if isinstance(author_channel_id_raw, dict):
            author_channel_id = author_channel_id_raw.get("value", "")
        else:
            author_channel_id = str(author_channel_id_raw) if author_channel_id_raw else ""

        text = snippet.get("textOriginal") or snippet.get("textDisplay") or ""

        return YouTubeComment(
            comment_id=comment_id,
            text=str(text).strip(),
            author_display_name=snippet.get("authorDisplayName", "Unknown"),
            author_channel_url=snippet.get("authorChannelUrl", ""),
            author_channel_id=author_channel_id,
            like_count=_safe_int(snippet.get("likeCount", 0)),
            published_at=snippet.get("publishedAt", ""),
            updated_at=snippet.get("updatedAt", ""),
            parent_id=parent_id,
            video_id=video_id,
        )


def _safe_int(value: Any, default: int = 0) -> int:
    """Безпечна конвертація у int."""
    if value is None:
        return default
    try:
        return int(value)
    except (ValueError, TypeError):
        return default
