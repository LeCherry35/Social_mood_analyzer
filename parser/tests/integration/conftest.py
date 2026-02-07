"""
Integration test fixtures.

Потребує running RabbitMQ + MongoDB:
    docker compose up -d mongo rabbitmq
"""

import os
import pytest

# Skip all integration tests if INTEGRATION env var not set
pytestmark = pytest.mark.integration

RABBITMQ_URI = os.getenv(
    "RABBITMQ_URI", "amqp://guest:guest@localhost:5672/"
)
MONGODB_URI = os.getenv(
    "MONGODB_URI",
    "mongodb://root:imnotthepassword@localhost:27017/social_mood_analyzer_test?authSource=admin",
)


@pytest.fixture
def rabbitmq_uri():
    return RABBITMQ_URI


@pytest.fixture
def mongodb_uri():
    return MONGODB_URI


@pytest.fixture
def integration_settings(monkeypatch):
    """Settings для integration тестів із локальними service URLs."""
    monkeypatch.setenv("YOUTUBE_API_KEY", "fake-for-integration")
    monkeypatch.setenv("RABBITMQ_URI", RABBITMQ_URI)
    monkeypatch.setenv("MONGODB_URI", MONGODB_URI)

    from external_api_connector.core.config import Settings
    return Settings()
