"""
Health check endpoints.

GET /health — статус сервісу + connectivity зовнішніх залежностей.
"""

import logging

from fastapi import APIRouter, Depends

from external_api_connector.api.dependencies import (
    get_app_settings,
    get_publisher,
)
from external_api_connector.core.config import Settings
from external_api_connector.infrastructure.messaging.rabbitmq_publisher import RabbitMQPublisher

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get(
    "/health",
    summary="Health check",
    description="Статус сервісу та з'єднань.",
)
async def health_check(
    settings: Settings = Depends(get_app_settings),
    publisher: RabbitMQPublisher | None = Depends(get_publisher),
):
    rabbitmq_ok = publisher is not None and publisher.is_connected

    youtube_configured = bool(settings.youtube_api_key)
    facebook_configured = bool(settings.rapidapi_key)

    all_healthy = youtube_configured  # мінімум YouTube повинен бути

    return {
        "status": "healthy" if all_healthy else "degraded",
        "service": "External API Connector",
        "version": "1.0.0",
        "checks": {
            "youtube_api_key": "configured" if youtube_configured else "missing",
            "rapidapi_key": "configured" if facebook_configured else "missing",
            "rabbitmq": "connected" if rabbitmq_ok else "disconnected",
        },
    }
