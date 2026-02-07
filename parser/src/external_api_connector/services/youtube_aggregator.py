"""
YouTube Aggregator — оркестрація головного сценарію збору коментарів.

Сценарій:
    1. Пошук top-K відео за текстовим запитом
    2. Для кожного відео: зібрати ВСІ comment threads (з пагінацією)
    3. Для кожного thread: зібрати ВСІ replies (якщо inline < total)
    4. Трансформувати у List[MessageEnvelope]
    5. Повернути CollectionResult

Відповідальність:
    - Координація між YouTubeClient і transformers
    - Обробка partial failures (якщо коментарі вимкнені для окремого відео)
    - Дотримання safety caps (MAX_TOTAL_COMMENTS)

НЕ відповідальний за:
    - Публікацію у RabbitMQ (це rabbitmq_publisher)
    - HTTP transport (це YouTubeClient)
    - Маппінг полів (це transformers)
"""

import logging
from typing import Optional, List

from external_api_connector.clients.youtube.client import YouTubeClient
from external_api_connector.clients.youtube.transformers import threads_to_envelopes
from external_api_connector.clients.youtube.constants import (
    DEFAULT_SEARCH_RESULTS,
    DEFAULT_COMMENT_THREADS,
    DEFAULT_COMMENT_ORDER,
    DEFAULT_SEARCH_ORDER,
    MAX_TOTAL_COMMENTS,
)
from external_api_connector.core.exceptions import APIClientError
from external_api_connector.models.rabbitmq import CollectionResult, MessageEnvelope
from external_api_connector.models.youtube import YouTubeVideoItem
from external_api_connector.utils.datetime_utils import normalize_to_utc

logger = logging.getLogger(__name__)


class YouTubeAggregator:
    """
    Агрегатор коментарів з YouTube.

    Інжектується через FastAPI Depends разом з YouTubeClient.
    Не створює клієнт самостійно — отримує готовий.
    """

    def __init__(self, client: YouTubeClient):
        self._client = client

    async def collect_comments(
        self,
        query: str,
        top_k: int = DEFAULT_SEARCH_RESULTS,
        max_threads_per_video: int = DEFAULT_COMMENT_THREADS,
        comment_order: str = DEFAULT_COMMENT_ORDER,
        search_order: str = DEFAULT_SEARCH_ORDER,
        fetch_all_replies: bool = True,
        published_after: Optional[str] = None,
        published_before: Optional[str] = None,
    ) -> CollectionResult:
        """
        Головний метод: повний pipeline збору коментарів.

        Args:
            query: Пошуковий запит
            top_k: Кількість відео для аналізу (1-50)
            max_threads_per_video: Максимум threads з кожного відео
            comment_order: Сортування коментарів (time | relevance)
            search_order: Сортування відео (relevance | date | viewCount)
            fetch_all_replies: Довантажувати всі replies через comments.list
            published_after: Фільтр дати (ISO 8601 або YYYY-MM-DD)
            published_before: Фільтр дати (ISO 8601 або YYYY-MM-DD)

        Returns:
            CollectionResult з усіма MessageEnvelope та метаданими збору
        """
        errors: List[str] = []

        # ── 1. Нормалізація дат ──────────────────────────────────
        try:
            norm_after = normalize_to_utc(published_after)
            norm_before = normalize_to_utc(published_before)
        except ValueError as exc:
            return CollectionResult(
                query=query,
                source="youtube",
                errors=[f"Invalid date format: {exc}"],
            )

        # ── 2. Пошук відео ───────────────────────────────────────
        try:
            videos = await self._client.search_videos(
                query=query,
                max_results=top_k,
                order=search_order,
                published_after=norm_after,
                published_before=norm_before,
            )
        except APIClientError as exc:
            logger.error("YouTube search failed for '%s': %s", query, exc.message)
            return CollectionResult(
                query=query,
                source="youtube",
                errors=[f"Search failed: {exc.message}"],
            )

        if not videos:
            logger.info("No videos found for query '%s'", query)
            return CollectionResult(query=query, source="youtube")

        logger.info(
            "Query '%s': found %d videos, collecting comments...",
            query, len(videos),
        )

        # ── 3. Збір коментарів з кожного відео ───────────────────
        all_envelopes: List[MessageEnvelope] = []
        items_analyzed = 0

        for video in videos:
            if len(all_envelopes) >= MAX_TOTAL_COMMENTS:
                logger.warning(
                    "Reached MAX_TOTAL_COMMENTS (%d), stopping collection",
                    MAX_TOTAL_COMMENTS,
                )
                errors.append(
                    f"Stopped at {MAX_TOTAL_COMMENTS} comments (safety cap)"
                )
                break

            video_envelopes = await self._collect_video_comments(
                video=video,
                query=query,
                max_threads=max_threads_per_video,
                comment_order=comment_order,
                fetch_all_replies=fetch_all_replies,
                errors=errors,
            )

            all_envelopes.extend(video_envelopes)
            if video_envelopes:
                items_analyzed += 1

        # ── 4. Фінальний cap ─────────────────────────────────────
        if len(all_envelopes) > MAX_TOTAL_COMMENTS:
            all_envelopes = all_envelopes[:MAX_TOTAL_COMMENTS]

        logger.info(
            "Query '%s': collected %d comments from %d/%d videos, %d errors",
            query, len(all_envelopes), items_analyzed, len(videos), len(errors),
        )

        return CollectionResult(
            query=query,
            source="youtube",
            items_analyzed=items_analyzed,
            total_comments=len(all_envelopes),
            messages=all_envelopes,
            errors=errors,
        )

    # ================================================================
    # PRIVATE: Збір коментарів одного відео
    # ================================================================

    async def _collect_video_comments(
        self,
        video: YouTubeVideoItem,
        query: str,
        max_threads: int,
        comment_order: str,
        fetch_all_replies: bool,
        errors: List[str],
    ) -> List[MessageEnvelope]:
        """
        Збирає коментарі з одного відео. Не кидає виключень —
        помилки записуються у errors list (partial failure tolerance).
        """
        try:
            threads = await self._client.fetch_all_comment_threads(
                video_id=video.video_id,
                max_threads=max_threads,
                order=comment_order,
                fetch_all_replies=fetch_all_replies,
            )
        except APIClientError as exc:
            msg = f"Video {video.video_id} ({video.title[:50]}): {exc.message}"
            logger.warning(msg)
            errors.append(msg)
            return []

        if not threads:
            return []

        envelopes = threads_to_envelopes(threads, search_query=query)

        logger.debug(
            "Video %s: %d threads → %d envelopes",
            video.video_id, len(threads), len(envelopes),
        )
        return envelopes
