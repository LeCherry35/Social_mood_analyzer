"""
YouTube-specific endpoints для debug та testing.

Ці endpoints дозволяють окремо тестувати search і comment threads
без повного pipeline collect.

Для production використовувати /comments/collect.
"""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from external_api_connector.api.dependencies import get_youtube_client
from external_api_connector.clients.youtube.client import YouTubeClient
from external_api_connector.core.exceptions import APIClientError
from external_api_connector.utils.datetime_utils import normalize_to_utc

logger = logging.getLogger(__name__)

router = APIRouter()


def _require_client(client: Optional[YouTubeClient]) -> YouTubeClient:
    """Guard: перевіряє що YouTube client доступний."""
    if not client:
        raise HTTPException(
            status_code=503,
            detail="YouTube client not configured (YOUTUBE_API_KEY missing)",
        )
    return client


@router.get(
    "/search",
    summary="Пошук відео на YouTube",
    description="Повертає top-K відео за текстовим запитом. Debug endpoint.",
)
async def search_videos(
    query: str = Query(..., min_length=1, description="Пошуковий запит"),
    max_results: int = Query(default=5, ge=1, le=50, description="Кількість відео"),
    order: str = Query(
        default="relevance",
        pattern="^(relevance|date|viewCount|rating|title)$",
        description="Сортування",
    ),
    published_after: Optional[str] = Query(
        default=None,
        description="Початок періоду (YYYY-MM-DD або ISO 8601)",
    ),
    published_before: Optional[str] = Query(
        default=None,
        description="Кінець періоду (YYYY-MM-DD або ISO 8601)",
    ),
    client: Optional[YouTubeClient] = Depends(get_youtube_client),
):
    yt = _require_client(client)

    try:
        norm_after = normalize_to_utc(published_after)
        norm_before = normalize_to_utc(published_before)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=f"Invalid date: {exc}")

    try:
        videos = await yt.search_videos(
            query=query,
            max_results=max_results,
            order=order,
            published_after=norm_after,
            published_before=norm_before,
        )
    except APIClientError as exc:
        raise HTTPException(status_code=exc.status_code or 502, detail=exc.message)

    return {
        "query": query,
        "count": len(videos),
        "videos": [v.model_dump() for v in videos],
    }


@router.get(
    "/threads/{video_id}",
    summary="Comment threads для відео",
    description="Повертає comment threads з повною пагінацією. Debug endpoint.",
)
async def get_comment_threads(
    video_id: str,
    max_threads: int = Query(default=20, ge=1, le=500, description="Максимум threads"),
    order: str = Query(
        default="time",
        pattern="^(time|relevance)$",
        description="Сортування коментарів",
    ),
    fetch_all_replies: bool = Query(
        default=True,
        description="Довантажувати ВСІ replies",
    ),
    client: Optional[YouTubeClient] = Depends(get_youtube_client),
):
    yt = _require_client(client)

    try:
        threads = await yt.fetch_all_comment_threads(
            video_id=video_id,
            max_threads=max_threads,
            order=order,
            fetch_all_replies=fetch_all_replies,
        )
    except APIClientError as exc:
        raise HTTPException(status_code=exc.status_code or 502, detail=exc.message)

    total_replies = sum(len(t.replies) for t in threads)

    return {
        "video_id": video_id,
        "threads_count": len(threads),
        "total_replies": total_replies,
        "total_comments": len(threads) + total_replies,
        "threads": [t.model_dump() for t in threads],
    }
