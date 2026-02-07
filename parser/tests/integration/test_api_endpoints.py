"""
Phase 3 — E2E / API endpoints через FastAPI TestClient.

TestClient — синхронний wrapper навколо httpx.ASGITransport,
тому не потребує реальних external API чи RabbitMQ.
Тестує HTTP routing, validation, serialization.
"""

import pytest
from unittest.mock import AsyncMock

from fastapi.testclient import TestClient

from external_api_connector.models.rabbitmq import CollectionResult, MessageEnvelope, CommentContent


@pytest.fixture
def test_client(monkeypatch):
    """TestClient з мокованими dependency overrides."""
    monkeypatch.setenv("YOUTUBE_API_KEY", "fake-test-key")
    monkeypatch.setenv("RAPIDAPI_KEY", "fake-rapid-key")

    from external_api_connector.main import app
    from external_api_connector.api.dependencies import (
        get_aggregator, get_publisher, get_message_factory,
    )
    from external_api_connector.services.aggregator import Aggregator
    from external_api_connector.infrastructure.messaging.message_factory import MessageFactory

    mock_aggregator = AsyncMock(spec=Aggregator)
    mock_aggregator.supported_sources = ["youtube", "facebook"]
    mock_aggregator.collect = AsyncMock(return_value=CollectionResult(
        query="test", source="youtube", items_analyzed=1, total_comments=1,
        messages=[MessageEnvelope(
            source="youtube", link="http://x",
            content=CommentContent(text="Mock comment"),
        )],
    ))

    app.dependency_overrides[get_aggregator] = lambda: mock_aggregator
    app.dependency_overrides[get_publisher] = lambda: None  # no RabbitMQ
    app.dependency_overrides[get_message_factory] = lambda: MessageFactory()

    client = TestClient(app, raise_server_exceptions=False)
    yield client

    app.dependency_overrides.clear()


class TestHealthEndpoints:

    def test_root(self, test_client):
        r = test_client.get("/")
        assert r.status_code == 200
        data = r.json()
        assert "endpoints" in data
        assert data["service"] == "External API Connector"

    def test_health(self, test_client):
        r = test_client.get("/health")
        assert r.status_code == 200

    def test_sources(self, test_client):
        r = test_client.get("/comments/sources")
        assert r.status_code == 200
        assert "youtube" in r.json()["sources"]


class TestCollectEndpoint:

    def test_youtube_collect(self, test_client):
        r = test_client.post("/comments/collect", json={
            "source": "youtube",
            "query": "test",
            "top_k": 1,
            "publish_to_rabbitmq": False,
        })
        assert r.status_code == 200
        data = r.json()
        assert data["source"] == "youtube"
        assert data["total_comments"] == 1
        assert len(data["messages"]) == 1
        assert data["rabbitmq_published"] is None

    def test_invalid_source_422(self, test_client):
        r = test_client.post("/comments/collect", json={
            "source": "twitter",
            "query": "test",
        })
        assert r.status_code == 422

    def test_empty_body_422(self, test_client):
        r = test_client.post("/comments/collect", json={})
        assert r.status_code == 422

    def test_missing_query_422(self, test_client):
        r = test_client.post("/comments/collect", json={
            "source": "youtube",
        })
        assert r.status_code == 422

    def test_publish_no_rabbitmq(self, test_client):
        """publish_to_rabbitmq=True але publisher=None → error in response."""
        r = test_client.post("/comments/collect", json={
            "source": "youtube",
            "query": "test",
            "publish_to_rabbitmq": True,
        })
        assert r.status_code == 200
        data = r.json()
        assert any("not available" in e for e in data["errors"])
