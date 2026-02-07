"""
FastAPI Dependency Injection.

Всі залежності створюються через Depends() — жоден роутер
не робить `YouTubeClient()` напряму.

Lifecycle:
    - Settings: singleton (lru_cache)
    - Clients: per-request (легкі, без state)
    - Aggregator: per-request (обгортка над клієнтами)
    - Publisher: app-level singleton (connection pooling)
    - MessageFactory: per-request (stateless)
"""

import logging
from typing import Optional

from fastapi import Depends

from external_api_connector.core.config import Settings, get_settings
from external_api_connector.clients.youtube.client import YouTubeClient
from external_api_connector.clients.facebook.client import FacebookClient
from external_api_connector.services.aggregator import Aggregator
from external_api_connector.services.youtube_aggregator import YouTubeAggregator
from external_api_connector.infrastructure.messaging.message_factory import MessageFactory
from external_api_connector.infrastructure.messaging.rabbitmq_publisher import RabbitMQPublisher

logger = logging.getLogger(__name__)


# ================================================================
# SETTINGS
# ================================================================

def get_app_settings() -> Settings:
    """Settings singleton."""
    return get_settings()


# ================================================================
# CLIENTS
# ================================================================

def get_youtube_client(
    settings: Settings = Depends(get_app_settings),
) -> Optional[YouTubeClient]:
    """
    YouTube client або None якщо API key не задано.

    Graceful degradation: якщо key порожній — повертає None,
    Aggregator обробить це як ValidationError.
    """
    if not settings.youtube_api_key:
        logger.warning("YOUTUBE_API_KEY not set, YouTube client disabled")
        return None
    return YouTubeClient(
        api_key=settings.youtube_api_key,
        timeout=settings.http_timeout,
    )


def get_facebook_client(
    settings: Settings = Depends(get_app_settings),
) -> Optional[FacebookClient]:
    """Facebook client або None якщо RapidAPI key не задано."""
    if not settings.rapidapi_key:
        logger.warning("RAPIDAPI_KEY not set, Facebook client disabled")
        return None
    return FacebookClient(
        api_key=settings.rapidapi_key,
        timeout=settings.http_timeout,
    )


# ================================================================
# AGGREGATORS
# ================================================================

def get_youtube_aggregator(
    client: Optional[YouTubeClient] = Depends(get_youtube_client),
) -> Optional[YouTubeAggregator]:
    """YouTube aggregator або None."""
    if not client:
        return None
    return YouTubeAggregator(client=client)


def get_aggregator(
    youtube_client: Optional[YouTubeClient] = Depends(get_youtube_client),
    facebook_client: Optional[FacebookClient] = Depends(get_facebook_client),
) -> Aggregator:
    """
    Unified aggregator з усіма доступними клієнтами.
    Завжди повертає Aggregator (навіть без клієнтів — для graceful errors).
    """
    return Aggregator(
        youtube_client=youtube_client,
        facebook_client=facebook_client,
    )


# ================================================================
# MESSAGING
# ================================================================

def get_message_factory(
    settings: Settings = Depends(get_app_settings),
) -> MessageFactory:
    """Message factory — stateless, per-request."""
    return MessageFactory(default_routing_key=settings.rabbitmq_routing_key)


# Publisher — managed at app level (lifespan), not per-request.
# See main.py lifespan for connect/close lifecycle.

_publisher_instance: Optional[RabbitMQPublisher] = None


def set_publisher(publisher: Optional[RabbitMQPublisher]) -> None:
    """Встановлюється з main.py lifespan."""
    global _publisher_instance
    _publisher_instance = publisher


def get_publisher() -> Optional[RabbitMQPublisher]:
    """
    RabbitMQ publisher (app-level singleton).

    Повертає None якщо publisher не підключений —
    роутери обробляють це як optional publish.
    """
    if _publisher_instance and _publisher_instance.is_connected:
        return _publisher_instance
    return None
