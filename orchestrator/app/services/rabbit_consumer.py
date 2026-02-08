import asyncio
import json
import traceback
from typing import Any, Dict, Optional

import aio_pika
from aio_pika import Message, DeliveryMode, ExchangeType
from aio_pika.abc import AbstractIncomingMessage
from fastapi import FastAPI

from app.services.pipeline import AgentsPipeline
from app.core import logger
from app.core.config import settings
from app.utils import utc_now_iso, parse_message_body


async def _publish_to_dlq(channel, message: AbstractIncomingMessage, reason: str, error: Optional[Exception] = None):
    # Publish message to DLX using DLQ routing key
    try:
        original_body = message.body.decode("utf-8", errors="replace")
        dlq_payload: Dict[str, Any] = {
            "original": {
                "body": original_body,
                "headers": dict(message.headers or {}),
                "routing_key": message.routing_key,
                "exchange": message.exchange,
                "delivery_tag": message.delivery_tag,
            },
            "error": {
                "reason": reason,
                "message": str(error) if error else None,
                "traceback": traceback.format_exc() if error else None,
            },
            "_meta": {
                "dlq_exchange": settings.RABBITMQ_DLQ_EXCHANGE,
                "dlq_queue": settings.RABBITMQ_DLQ,
                "timestamp": utc_now_iso(),
                "source_queue": settings.RABBITMQ_QUEUE,
            },
        }
        dlx = await channel.get_exchange(settings.RABBITMQ_DLQ_EXCHANGE)
        await dlx.publish(
            Message(
                body=json.dumps(dlq_payload, ensure_ascii=False).encode("utf-8"),
                delivery_mode=DeliveryMode.PERSISTENT,
                content_type="application/json",
                headers={"x-dead-lettered": True, "x-reason": reason},
            ),
            routing_key=settings.RABBITMQ_DLQ_ROUTING_KEY,
        )
        logger.info(
            f"Published message to DLQ exchange='{settings.RABBITMQ_DLQ_EXCHANGE}' "
            f"rk='{settings.RABBITMQ_DLQ_ROUTING_KEY}' (reason={reason})."
        )
    except Exception as e:
        # If even DLQ publish fails, log error and continue to ack to avoid poison loop
        logger.error(f"Failed to publish to DLQ: {e}")


async def _connect_with_retries(uri: str):
    # Try to connect with exponential backoff; cancel-safe
    delay = 1.0
    max_delay = 20.0
    attempt = 0
    while True:
        try:
            return await aio_pika.connect_robust(uri)
        except asyncio.CancelledError:
            raise
        except Exception as e:
            attempt += 1
            logger.warning(f"RabbitMQ connect failed (attempt {attempt}): {e}. Retrying in {delay:.1f}s...")
            await asyncio.sleep(delay)
            delay = min(max_delay, delay * 1.5)


async def run_rabbit_consumer(app: FastAPI):
    """
    Connect to RabbitMQ, consume messages from the main queue, and persist them to MongoDB.
    On any processing error, publish to DLQ (via DLX) and ACK the original message.
    """
    # Establish robust connection with retries (auto-reconnect afterward)
    connection = await _connect_with_retries(settings.RABBITMQ_URI)
    app.state.rabbit_connection = connection
    channel = await connection.channel()
    await channel.set_qos(prefetch_count=settings.RABBITMQ_PREFETCH)

    # Declare main exchange (DIRECT) and DLX
    exchange = await channel.declare_exchange(
        settings.RABBITMQ_EXCHANGE,
        ExchangeType.DIRECT if settings.RABBITMQ_EXCHANGE_TYPE.lower() == "direct" else ExchangeType.TOPIC,
        durable=True,
    )
    dlx = await channel.declare_exchange(
        settings.RABBITMQ_DLQ_EXCHANGE,
        ExchangeType.DIRECT,
        durable=True,
    )

    # Declare main queue with DLX arguments and bind to main exchange
    queue = await channel.declare_queue(
        settings.RABBITMQ_QUEUE,
        durable=True,
        arguments={
            "x-dead-letter-exchange": settings.RABBITMQ_DLQ_EXCHANGE,
            "x-dead-letter-routing-key": settings.RABBITMQ_DLQ_ROUTING_KEY,
        },
    )
    await queue.bind(exchange, routing_key=settings.RABBITMQ_ROUTING_KEY)

    # Declare DLQ and bind to DLX
    dlq_queue = await channel.declare_queue(
        settings.RABBITMQ_DLQ,
        durable=True,
    )
    await dlq_queue.bind(dlx, routing_key=settings.RABBITMQ_DLQ_ROUTING_KEY)

    logger.info(
        f"RabbitMQ connected. Exchange={settings.RABBITMQ_EXCHANGE} (type={settings.RABBITMQ_EXCHANGE_TYPE}), "
        f"Queue={settings.RABBITMQ_QUEUE}, DLX={settings.RABBITMQ_DLQ_EXCHANGE}, DLQ={settings.RABBITMQ_DLQ}, "
        f"prefetch={settings.RABBITMQ_PREFETCH}"
    )

    async def handle_message(message: AbstractIncomingMessage):
        # Manual ACK flow to control DLQ publishing and avoid requeue loops
        try:
            doc = await parse_message_body(message)
            if doc is None:
                # Route unparsable message to DLQ, then ACK original
                await _publish_to_dlq(channel, message, reason="parse_error", error=None)
                await message.ack()
                return

            pipeline = AgentsPipeline(app=app, doc=doc)
            result = await pipeline()
            if not result:
                await _publish_to_dlq(channel, message, reason="pipline_return_null", error=None)
                await message.ack()
                return

            # Success — ACK original message
            await message.ack()

        except Exception as e:
            # Any exception — publish to DLQ with error details, then ACK original
            logger.error(f"Error during message handling: {e}")
            try:
                await _publish_to_dlq(channel, message, reason="processing_error", error=e)
            finally:
                try:
                    await message.ack()
                except Exception as ack_err:
                    logger.error(f"Failed to ACK message after DLQ publish: {ack_err}")

    # Start consuming (subscribe once; reuse declared queue)
    try:
        consumer_tag = await queue.consume(handle_message, no_ack=False)
        logger.info(f"Consumer started with tag={consumer_tag}")
    except Exception as e:
        logger.error(f"Failed to start consumer on queue '{settings.RABBITMQ_QUEUE}': {e}")
        await asyncio.sleep(2.0)
        consumer_tag = await queue.consume(handle_message, no_ack=False)
        logger.info(f"Consumer started after retry with tag={consumer_tag}")

    # Keep the task alive
    try:
        while True:
            await asyncio.sleep(3600)
    except asyncio.CancelledError:
        # Cancel consumption on shutdown
        try:
            await queue.cancel(consumer_tag)
        except Exception as e:
            logger.error(f"Error cancelling consumer: {e}")
        raise
    finally:
        try:
            await channel.close()
        except Exception as e:
            logger.error(f"Error closing channel: {e}")
