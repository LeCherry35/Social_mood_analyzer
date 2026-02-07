"""
Unified Aggregator — єдиний інтерфейс для збору коментарів з усіх платформ.

Навіщо:
    - API роутери не знають про специфіку платформ
    - Один endpoint /comments/collect може працювати з youtube, facebook, etc.
    - Легко додати нову платформу: створити aggregator + зареєструвати тут

Патерн: Strategy через dict dispatch (не inheritance — YAGNI для 2-3 платформ).
"""

import logging
from typing import Optional, List

from external_api_connector.clients.youtube.client import YouTubeClient
from external_api_connector.clients.facebook.client import FacebookClient
from external_api_connector.clients.facebook.transformers import fb_comments_to_envelopes
from external_api_connector.core.exceptions import APIClientError, ValidationError
from external_api_connector.models.rabbitmq import CollectionResult, MessageEnvelope
from external_api_connector.services.youtube_aggregator import YouTubeAggregator

logger = logging.getLogger(__name__)


class Aggregator:
    """
    Фасад для збору коментарів з будь-якої підтримуваної платформи.

    Інжектується через FastAPI Depends з усіма клієнтами.
    """

    def __init__(
        self,
        youtube_client: Optional[YouTubeClient] = None,
        facebook_client: Optional[FacebookClient] = None,
    ):
        self._youtube: Optional[YouTubeAggregator] = None
        self._facebook_client = facebook_client

        if youtube_client:
            self._youtube = YouTubeAggregator(client=youtube_client)

    @property
    def supported_sources(self) -> List[str]:
        """Список доступних платформ (на основі наявних клієнтів)."""
        sources = []
        if self._youtube:
            sources.append("youtube")
        if self._facebook_client:
            sources.append("facebook")
        return sources

    # ================================================================
    # PUBLIC: Unified collect
    # ================================================================

    async def collect(
        self,
        source: str,
        query: str,
        *,
        top_k: int = 5,
        max_threads_per_video: int = 20,
        max_comments: int = 50,
        comment_order: str = "time",
        search_order: str = "relevance",
        fetch_all_replies: bool = True,
        published_after: Optional[str] = None,
        published_before: Optional[str] = None,
    ) -> CollectionResult:
        """
        Збір коментарів з вказаної платформи.

        Args:
            source: Платформа (youtube | facebook)
            query: Пошуковий запит
            top_k: Кількість відео/постів для аналізу
            max_threads_per_video: Максимум threads на відео (YouTube)
            max_comments: Максимум коментарів на пост (Facebook)
            comment_order: Сортування коментарів
            search_order: Сортування пошуку
            fetch_all_replies: Довантажувати replies (YouTube)
            published_after: Фільтр початку періоду
            published_before: Фільтр кінця періоду

        Returns:
            CollectionResult

        Raises:
            ValidationError: Якщо платформа не підтримується або не сконфігурована
        """
        source_lower = source.strip().lower()

        if source_lower == "youtube":
            return await self._collect_youtube(
                query=query,
                top_k=top_k,
                max_threads_per_video=max_threads_per_video,
                comment_order=comment_order,
                search_order=search_order,
                fetch_all_replies=fetch_all_replies,
                published_after=published_after,
                published_before=published_before,
            )

        if source_lower == "facebook":
            return await self._collect_facebook(
                query=query,
                top_k=top_k,
                max_comments=max_comments,
            )

        raise ValidationError(
            message=f"Unsupported source: '{source}'. Available: {self.supported_sources}"
        )

    # ================================================================
    # PRIVATE: Platform dispatchers
    # ================================================================

    async def _collect_youtube(
        self,
        query: str,
        top_k: int,
        max_threads_per_video: int,
        comment_order: str,
        search_order: str,
        fetch_all_replies: bool,
        published_after: Optional[str],
        published_before: Optional[str],
    ) -> CollectionResult:
        """Делегує до YouTubeAggregator."""
        if not self._youtube:
            raise ValidationError(
                message="YouTube client not configured (missing YOUTUBE_API_KEY)"
            )

        return await self._youtube.collect_comments(
            query=query,
            top_k=top_k,
            max_threads_per_video=max_threads_per_video,
            comment_order=comment_order,
            search_order=search_order,
            fetch_all_replies=fetch_all_replies,
            published_after=published_after,
            published_before=published_before,
        )

    async def _collect_facebook(
        self,
        query: str,
        top_k: int,
        max_comments: int,
    ) -> CollectionResult:
        """
        Збір коментарів з Facebook.

        Workflow:
            1. Пошук постів за запитом
            2. Для кожного поста — збір коментарів
            3. Трансформація у MessageEnvelope
        """
        if not self._facebook_client:
            raise ValidationError(
                message="Facebook client not configured (missing RAPIDAPI_KEY)"
            )

        errors: List[str] = []

        # ── 1. Пошук постів ──────────────────────────────────────
        try:
            posts = await self._facebook_client.search_posts(
                query=query,
                max_results=top_k,
            )
        except APIClientError as exc:
            logger.error("Facebook search failed for '%s': %s", query, exc.message)
            return CollectionResult(
                query=query,
                source="facebook",
                errors=[f"Search failed: {exc.message}"],
            )

        if not posts:
            return CollectionResult(query=query, source="facebook")

        # ── 2. Збір коментарів з кожного поста ────────────────────
        all_envelopes: List[MessageEnvelope] = []
        posts_analyzed = 0

        for post in posts:
            try:
                comments = await self._facebook_client.get_post_comments(
                    post_id=post.post_id,
                    max_results=max_comments,
                )
            except APIClientError as exc:
                msg = f"Post {post.post_id}: {exc.message}"
                logger.warning(msg)
                errors.append(msg)
                continue

            if not comments:
                continue

            envelopes = fb_comments_to_envelopes(
                comments=comments,
                search_query=query,
                post_url=post.url,
            )
            all_envelopes.extend(envelopes)
            posts_analyzed += 1

        logger.info(
            "Facebook '%s': %d comments from %d/%d posts, %d errors",
            query, len(all_envelopes), posts_analyzed, len(posts), len(errors),
        )

        return CollectionResult(
            query=query,
            source="facebook",
            items_analyzed=posts_analyzed,
            total_comments=len(all_envelopes),
            messages=all_envelopes,
            errors=errors,
        )
