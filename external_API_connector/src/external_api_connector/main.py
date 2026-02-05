from fastapi import FastAPI, Query, HTTPException, Path
from typing import Optional
import os
from datetime import datetime, timezone
from external_api_connector.client import (
    fetch_youtube_comments,
    fetch_comment_by_id
)

app = FastAPI(
    title="External API Connector",
    description="Unified API for YouTube, Instagram, TikTok",
    version="0.1.0"
)


@app.get("/youtube/comments")
async def get_comments(
    video_id: str = Query(..., description="YouTube Video ID"),
    max_results: int = Query(default=10, ge=1, le=100, description="Maximum number of comments to return"),
    order: str = Query(default="time", pattern="^(time|relevance)$", description="Sort order: 'time' or 'relevance'")
):
    """
    Отримати коментарі з YouTube відео з повною інформацією.
    
    **Параметри:**
    - **video_id**: YouTube Video ID (обов'язковий)
    - **max_results**: Кількість коментарів (1-100, default: 10)
    - **order**: Сортування ('time' | 'relevance', default: 'time')
    
    **Повертає:**
    - Список коментарів з усіма метаданими та відповідями
    """
    try:
        return await fetch_youtube_comments(video_id, max_results, order)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/youtube/comments/{comment_id}")
async def get_comment_by_id(
    comment_id: str = Path(..., description="YouTube Comment ID")
):
    """
    Отримати конкретний коментар за ID.
    
    **Параметри:**
    - **comment_id**: ID коментаря
    
    **Повертає:**
    - Об'єкт коментаря або 404
    """
    comment = await fetch_comment_by_id(comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    return comment



@app.get("/health")
async def health_check():
    """
    Розширений health check endpoint для моніторингу.
    
    **Повертає:**
    - Статус сервісу
    - Версію
    - Timestamp
    - Конфігурацію API
    - Статус залежностей
    """
    from dotenv import load_dotenv
    import httpx
    
    load_dotenv()
    
    # Базова інформація
    health_status = {
        "status": "healthy",
        "service": "external-api-connector",
        "version": "0.1.0",
        "timestamp": datetime.now(timezone.utc).isoformat() + "Z",
        "environment": os.getenv("ENVIRONMENT", "development")
    }
    
    # Перевірка конфігурації
    youtube_api_key = os.getenv("YOUTUBE_API_KEY")
    health_status["configuration"] = {
        "youtube_api_configured": youtube_api_key is not None and len(youtube_api_key) > 0,
        "youtube_api_key_length": len(youtube_api_key) if youtube_api_key else 0
    }
    
    # Перевірка доступності YouTube API (опціонально)
    youtube_api_status = "unknown"
    try:
        if youtube_api_key:
            async with httpx.AsyncClient(timeout=3.0) as client:
                response = await client.get(
                    "https://www.googleapis.com/youtube/v3/commentThreads",
                    params={
                        "part": "snippet",
                        "videoId": "dQw4w9WgXcQ",  # Тестове відео
                        "key": youtube_api_key,
                        "maxResults": 1
                    }
                )
                youtube_api_status = "available" if response.status_code == 200 else f"error_{response.status_code}"
    except Exception as e:
        youtube_api_status = f"unreachable: {str(e)}"
    
    health_status["dependencies"] = {
        "youtube_api": youtube_api_status
    }
    
    return health_status

