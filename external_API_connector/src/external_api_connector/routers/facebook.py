# src/external_api_connector/routers/facebook.py

"""
Facebook API endpoints (через RapidAPI).
"""

from fastapi import APIRouter, Query, HTTPException, Path
from typing import Optional

from external_api_connector.clients import FacebookClient, APIClientError

router = APIRouter()

@router.get("/search/posts")
async def search_facebook_posts(
    query: str = Query(..., description="Search query", min_length=1),
    start_date: Optional[str] = Query(
        None,
        pattern=r"^\d{4}-\d{2}-\d{2}$",
        description="⚠️ NOT SUPPORTED by this API endpoint"
    ),
    end_date: Optional[str] = Query(
        None,
        pattern=r"^\d{4}-\d{2}-\d{2}$",
        description="⚠️ NOT SUPPORTED by this API endpoint"
    ),
    max_results: int = Query(default=10, ge=1, le=100, description="Maximum results")
):
    """
    Пошук постів на Facebook через RapidAPI.
    
    **⚠️ ВАЖЛИВО:**
    - `start_date` та `end_date` параметри НЕ ПІДТРИМУЮТЬСЯ цим RapidAPI endpoint
    - API повертає найрелевантніші пости без date filtering
    
    **Параметри:**
    - **query**: Пошуковий запит (обов'язковий)
    - **max_results**: Кількість результатів (1-100, default: 10)
    
    **Повертає:**
    - Список постів з метаданими, статистикою реакцій
    """
    try:
        client = FacebookClient()
        
        # ⚠️ start_date та end_date ігноруються API
        posts = await client.search_posts(
            query=query,
            max_results=max_results
        )
        
        return posts
    except APIClientError as e:
        raise HTTPException(status_code=e.status_code or 500, detail=e.message)


@router.get("/posts/{post_id}/comments")
async def get_facebook_post_comments(
    post_id: str = Path(..., description="Facebook Post ID"),
    max_results: int = Query(default=50, ge=1, le=100, description="Maximum comments")
):
    """
    Отримати коментарі до Facebook поста.
    
    **Параметри:**
    - **post_id**: Facebook Post ID
    - **max_results**: Кількість коментарів (1-100, default: 50)
    """
    try:
        client = FacebookClient()
        comments = await client.get_post_comments(post_id, max_results)
        return comments
    except APIClientError as e:
        raise HTTPException(status_code=e.status_code or 500, detail=e.message)