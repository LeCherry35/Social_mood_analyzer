"""
RabbitMQ Publisher — з'єднання, topology, публікація повідомлень.

Topology (оголошується автоматично при connect):

    comments.x (direct exchange)
        │
        │ routing_key: comments.ingest
        ▼
    comments.q (durable queue)
        │ x-dead-letter-exchange: comments.x.dlx
        │ x-dead-letter-routing-key: comments.dead
        ▼
    comments.x.dlx (direct exchange)
        │
        │ routing_key: comments.dead
        ▼
    comments.dlq (durable queue, для аналізу помилок)

Відповідальність:
    - Lifecycle з'єднання (connect / close)
    - Оголошення exchanges, queues, bindings
    - Публікація повідомлень з persistent delivery
    - Publisher confirms (підтвердження від broker)
    - Batch publish для CollectionResult

Використання:
    publisher = RabbitMQPublisher(settings)
    await publisher.connect()
    stats = await publisher.publish_batch(prepared_messages)
    await publisher.close()

    # Або як async context manager:
    async with RabbitMQPublisher(settings) as publisher:
        stats = await publisher.publish_batch(prepared_messages)
"""

import logging
from dataclasses import dataclass, field
from typing import List, Optional

import aio_pika
from aio_pika import DeliveryMode, Message as AMQPMessage

from external_api_connector.core.config import Settings
from external_api_connector.core.exceptions import MessagingError, PublishError
from external_api_connector.infrastructure.messaging.message_factory import PreparedMessage

logger = logging.getLogger(__name__)


@dataclass
class PublishStats:
    """Статистика публікації batch."""
    total: int = 0
    published: int = 0
    failed: int = 0
    errors: List[str] = field(default_factory=list)

    @property
    def success_rate(self) -> float:
        return self.published / self.total if self.total > 0 else 0.0


class RabbitMQPublisher:
    """
    Async publisher для RabbitMQ через aio-pika.

    Підтримує async context manager для автоматичного cleanup.
    """

    def __init__(self, settings: Settings):
        self._uri = settings.rabbitmq_uri
        self._exchange_name = settings.rabbitmq_exchange
        self._routing_key = settings.rabbitmq_routing_key
        self._queue_name = settings.rabbitmq_queue

        # DLX config
        self._dlx_name = f"{self._exchange_name}.dlx"
        self._dlq_name = f"{self._queue_name}.dlq"
        self._dlx_routing_key = "comments.dead"

        # Connection state
        self._connection: Optional[aio_pika.abc.AbstractRobustConnection] = None
        self._channel: Optional[aio_pika.abc.AbstractChannel] = None
        self._exchange: Optional[aio_pika.abc.AbstractExchange] = None

    # ================================================================
    # LIFECYCLE
    # ================================================================

    async def connect(self) -> None:
        """
        Відкриває з'єднання, канал і оголошує topology.

        Raises:
            MessagingError: Якщо з'єднання не вдалось
        """
        try:
            self._connection = await aio_pika.connect_robust(self._uri)
            self._channel = await self._connection.channel()

            # Publisher confirms — channel підтверджує кожне повідомлення
            await self._channel.set_qos(prefetch_count=1)

            await self._declare_topology()

            logger.info(
                "Connected to RabbitMQ, exchange=%s, queue=%s",
                self._exchange_name, self._queue_name,
            )

        except Exception as exc:
            raise MessagingError(
                message=f"Failed to connect to RabbitMQ at {self._uri}: {exc}"
            ) from exc

    async def close(self) -> None:
        """Закриває з'єднання та канал."""
        if self._channel and not self._channel.is_closed:
            await self._channel.close()
        if self._connection and not self._connection.is_closed:
            await self._connection.close()

        self._exchange = None
        self._channel = None
        self._connection = None
        logger.info("RabbitMQ connection closed")

    async def __aenter__(self) -> "RabbitMQPublisher":
        await self.connect()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        await self.close()

    # ================================================================
    # TOPOLOGY DECLARATION
    # ================================================================

    async def _declare_topology(self) -> None:
        """
        Оголошує exchange, queue, DLX, DLQ та bindings.

        Idempotent — безпечно викликати повторно.
        """
        assert self._channel is not None

        # ── 1. Dead Letter Exchange + Queue ───────────────────────
        dlx = await self._channel.declare_exchange(
            self._dlx_name,
            aio_pika.ExchangeType.DIRECT,
            durable=True,
        )
        dlq = await self._channel.declare_queue(
            self._dlq_name,
            durable=True,
        )
        await dlq.bind(dlx, routing_key=self._dlx_routing_key)

        # ── 2. Main Exchange ──────────────────────────────────────
        self._exchange = await self._channel.declare_exchange(
            self._exchange_name,
            aio_pika.ExchangeType.DIRECT,
            durable=True,
        )

        # ── 3. Main Queue (з DLX) ────────────────────────────────
        main_queue = await self._channel.declare_queue(
            self._queue_name,
            durable=True,
            arguments={
                "x-dead-letter-exchange": self._dlx_name,
                "x-dead-letter-routing-key": self._dlx_routing_key,
            },
        )
        await main_queue.bind(self._exchange, routing_key=self._routing_key)

        logger.debug(
            "Topology declared: %s → %s (DLX: %s → %s)",
            self._exchange_name, self._queue_name,
            self._dlx_name, self._dlq_name,
        )

    # ================================================================
    # PUBLISH
    # ================================================================

    async def publish_one(self, prepared: PreparedMessage) -> bool:
        """
        Публікує одне повідомлення.

        Args:
            prepared: Серіалізоване повідомлення з MessageFactory

        Returns:
            True якщо успішно, False якщо помилка

        Raises:
            PublishError: Якщо exchange не ініціалізований
        """
        if not self._exchange:
            raise PublishError(
                message="Publisher not connected. Call connect() first."
            )

        routing_key = prepared.routing_key or self._routing_key

        message = AMQPMessage(
            body=prepared.body,
            content_type="application/json",
            content_encoding="utf-8",
            delivery_mode=DeliveryMode.PERSISTENT,
            message_id=prepared.message_id,
            headers=prepared.headers,
        )

        try:
            await self._exchange.publish(
                message,
                routing_key=routing_key,
            )
            return True

        except Exception as exc:
            logger.error(
                "Failed to publish message %s: %s",
                prepared.message_id, exc,
            )
            return False

    async def publish_batch(
        self,
        messages: List[PreparedMessage],
    ) -> PublishStats:
        """
        Публікує batch повідомлень.

        Не зупиняється при помилці окремого повідомлення (partial failure tolerance).

        Args:
            messages: Список PreparedMessage з MessageFactory

        Returns:
            PublishStats зі статистикою

        Raises:
            PublishError: Якщо publisher не підключений
        """
        if not self._exchange:
            raise PublishError(
                message="Publisher not connected. Call connect() first."
            )

        stats = PublishStats(total=len(messages))

        for prepared in messages:
            try:
                success = await self.publish_one(prepared)
                if success:
                    stats.published += 1
                else:
                    stats.failed += 1
                    stats.errors.append(
                        f"Publish returned False for {prepared.message_id}"
                    )
            except Exception as exc:
                stats.failed += 1
                stats.errors.append(
                    f"Message {prepared.message_id}: {exc}"
                )

        logger.info(
            "Batch publish: %d/%d succeeded (%.1f%%), %d failed",
            stats.published, stats.total,
            stats.success_rate * 100,
            stats.failed,
        )

        return stats

    # ================================================================
    # HEALTH CHECK
    # ================================================================

    @property
    def is_connected(self) -> bool:
        """Чи є активне з'єднання з RabbitMQ."""
        return (
            self._connection is not None
            and not self._connection.is_closed
            and self._channel is not None
            and not self._channel.is_closed
        )
