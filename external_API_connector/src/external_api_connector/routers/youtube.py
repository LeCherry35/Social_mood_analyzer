# src/external_api_connector/routers/youtube.py

"""
YouTube API endpoints.
"""

from fastapi import APIRouter, Query, HTTPException, Path

from external_api_connector.clients import YouTubeClient, APIClientError

router = APIRouter()


@router.get("/comments")
async def get_youtube_comments(
    video_id: str = Query(..., description="YouTube Video ID"),
    max_results: int = Query(default=10, ge=1, le=100, description="Maximum number of comments"),
    order: str = Query(default="time", pattern="^(time|relevance)$", description="Sort order")
):
    """
    Отримати коментарі з YouTube відео.
    
    **Параметри:**
    - **video_id**: YouTube Video ID (обов'язковий)
    - **max_results**: Кількість коментарів (1-100, default: 10)
    - **order**: Сортування ('time' | 'relevance', default: 'time')
    """
    try:
        client = YouTubeClient()
        comments = await client.fetch_comments(video_id, max_results, order)
        return comments
    except APIClientError as e:
        raise HTTPException(status_code=e.status_code or 500, detail=e.message)


@router.get("/comments/{comment_id}")
async def get_youtube_comment_by_id(
    comment_id: str = Path(..., description="YouTube Comment ID")
):
    """Отримати конкретний коментар за ID."""
    try:
        client = YouTubeClient()
        comment = await client.fetch_comment_by_id(comment_id)
        
        if not comment:
            raise HTTPException(status_code=404, detail="Comment not found")
        
        return comment
    except APIClientError as e:
        raise HTTPException(status_code=e.status_code or 500, detail=e.message)