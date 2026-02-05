# src/external_api_connector/routers/health.py

"""
Health check endpoints.
"""

from fastapi import APIRouter
from datetime import datetime, timezone
import os

router = APIRouter()


@router.get("/health")
async def health_check():
    """
    Базовий health check для всіх сервісів.
    """
    from external_api_connector.clients import YouTubeClient, FacebookClient, APIClientError
    
    youtube_status = "not_configured"
    facebook_status = "not_configured"
    
    # Перевірка YouTube
    try:
        youtube_key = os.getenv("YOUTUBE_API_KEY")
        if youtube_key:
            youtube_status = "configured"
    except Exception:
        youtube_status = "error"
    
    # Перевірка Facebook (RapidAPI)
    try:
        rapidapi_key = os.getenv("RAPIDAPI_KEY")
        if rapidapi_key:
            facebook_status = "configured"
    except Exception:
        facebook_status = "error"
    
    return {
        "status": "healthy",
        "service": "external-api-connector",
        "version": "0.2.0",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "apis": {
            "youtube": youtube_status,
            "facebook": facebook_status
        }
    }