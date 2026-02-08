from __future__ import annotations

import aio_pika
from aio_pika import ExchangeType, Message, DeliveryMode
from aio_pika.abc import AbstractRobustConnection, AbstractRobustChannel, AbstractRobustExchange
import structlog

from collector_service.core.exceptions import PublishError
from collector_service.core.config import Settings

log = structlog.get_logger()


class RabbitPublisher:
    def __init__(self, settings: Settings):
        self._s = settings
        self._conn: AbstractRobustConnection | None = None
        self._ch: AbstractRobustChannel | None = None
        self._exchange: AbstractRobustExchange | None = None

    async def connect(self) -> None:
        try:
            self._conn = await aio_pika.connect_robust(self._s.rabbitmq_url)
            self._ch = await self._conn.channel(publisher_confirms=True)

            # Exchange + DLX
            self._exchange = await self._ch.declare_exchange(
                self._s.rabbitmq_exchange,
                ExchangeType.DIRECT,
                durable=True,
            )
            dlx = await self._ch.declare_exchange(
                self._s.rabbitmq_dlx,
                ExchangeType.DIRECT,
                durable=True,
            )

            # DLQ
            dlq = await self._ch.declare_queue(self._s.rabbitmq_dlq, durable=True)
            await dlq.bind(dlx, routing_key=self._s.rabbitmq_dlq)

            # Main queue with DLX routing
            queue = await self._ch.declare_queue(
                self._s.rabbitmq_queue,
                durable=True,
                arguments={
                    "x-dead-letter-exchange": self._s.rabbitmq_dlx,
                    "x-dead-letter-routing-key": self._s.rabbitmq_dlq,
                },
            )
            await queue.bind(self._exchange, routing_key=self._s.rabbitmq_queue)

            log.info("rabbitmq_connected", exchange=self._s.rabbitmq_exchange, queue=self._s.rabbitmq_queue)
        except Exception as e:
            raise PublishError(f"RabbitMQ connect/topology failed: {e}") from e

    async def close(self) -> None:
        try:
            if self._ch and not self._ch.is_closed:
                await self._ch.close()
            if self._conn and not self._conn.is_closed:
                await self._conn.close()
            log.info("rabbitmq_closed")
        except Exception:
            # close не має валити сервіс
            log.warning("rabbitmq_close_failed")

    async def publish(self, body: bytes, routing_key: str | None = None) -> None:
        if not self._exchange:
            raise PublishError("Publisher not connected (exchange is None)")

        rk = routing_key or self._s.rabbitmq_queue
        msg = Message(
            body=body,
            delivery_mode=DeliveryMode.PERSISTENT,
            content_type="application/json",
        )

        try:
            await self._exchange.publish(msg, routing_key=rk)
            log.info("message_published", routing_key=rk, size_bytes=len(body))
        except Exception as e:
            raise PublishError(f"Publish failed: {e}") from e
        
    def is_connected(self) -> bool:
        return self._exchange is not None and self._ch is not None and self._conn is not None

