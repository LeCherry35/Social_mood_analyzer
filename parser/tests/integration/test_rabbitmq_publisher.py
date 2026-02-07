"""
Phase 2.1 — RabbitMQ Publisher integration tests.

Потребує: docker compose up -d rabbitmq
Запуск: pytest tests/integration/ -v -m integration
"""

import pytest

from external_api_connector.infrastructure.messaging.rabbitmq_publisher import (
    RabbitMQPublisher,
)
from external_api_connector.infrastructure.messaging.message_factory import (
    MessageFactory,
)
from external_api_connector.models.rabbitmq import MessageEnvelope, CommentContent
from external_api_connector.core.exceptions import PublishError


def _make_envelope(text="Integration test comment"):
    return MessageEnvelope(
        source="youtube",
        link="https://youtube.com/watch?v=int_test",
        content=CommentContent(text=text),
        search_query="integration-test",
    )


@pytest.mark.integration
class TestPublisherConnect:

    @pytest.mark.asyncio
    async def test_connect_and_topology(self, integration_settings):
        """connect() створює topology (exchange, queue, DLX, DLQ)."""
        publisher = RabbitMQPublisher(integration_settings)

        await publisher.connect()
        assert publisher.is_connected is True

        await publisher.close()
        assert publisher.is_connected is False

    @pytest.mark.asyncio
    async def test_context_manager(self, integration_settings):
        async with RabbitMQPublisher(integration_settings) as pub:
            assert pub.is_connected is True
        assert pub.is_connected is False

    @pytest.mark.asyncio
    async def test_idempotent_topology(self, integration_settings):
        """connect() двічі — без помилок."""
        pub = RabbitMQPublisher(integration_settings)
        await pub.connect()
        await pub.close()
        await pub.connect()  # second connect
        assert pub.is_connected
        await pub.close()


@pytest.mark.integration
class TestPublishMessages:

    @pytest.mark.asyncio
    async def test_publish_one(self, integration_settings):
        factory = MessageFactory()
        envelope = _make_envelope()
        prepared = factory.prepare(envelope)

        async with RabbitMQPublisher(integration_settings) as pub:
            success = await pub.publish_one(prepared)
            assert success is True

    @pytest.mark.asyncio
    async def test_publish_batch(self, integration_settings):
        factory = MessageFactory()
        envelopes = [_make_envelope(f"batch msg {i}") for i in range(10)]
        prepared = factory.prepare_batch(envelopes)

        async with RabbitMQPublisher(integration_settings) as pub:
            stats = await pub.publish_batch(prepared)
            assert stats.total == 10
            assert stats.published == 10
            assert stats.failed == 0

    @pytest.mark.asyncio
    async def test_publish_not_connected_raises(self, integration_settings):
        pub = RabbitMQPublisher(integration_settings)
        factory = MessageFactory()
        prepared = factory.prepare(_make_envelope())

        with pytest.raises(PublishError, match="not connected"):
            await pub.publish_one(prepared)


@pytest.mark.integration
class TestPublisherReconnect:

    @pytest.mark.asyncio
    async def test_reconnect(self, integration_settings):
        pub = RabbitMQPublisher(integration_settings)
        await pub.connect()
        await pub.close()
        assert pub.is_connected is False

        await pub.connect()
        assert pub.is_connected is True

        factory = MessageFactory()
        prepared = factory.prepare(_make_envelope())
        success = await pub.publish_one(prepared)
        assert success is True

        await pub.close()
