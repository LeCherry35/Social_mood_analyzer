from fastapi import Request

from collector_service.core.config import Settings, get_settings
from collector_service.messaging.publisher import RabbitPublisher
from collector_service.clients.youtube import YouTubeClient
from collector_service.clients.anthropic import AnthropicValidatorClient


def get_settings_dep() -> Settings:
    return get_settings()


def get_publisher(request: Request) -> RabbitPublisher:
    return request.app.state.publisher


def get_youtube(request: Request) -> YouTubeClient:
    return request.app.state.youtube


def get_anthropic(request: Request) -> AnthropicValidatorClient:
    return request.app.state.anthropic
