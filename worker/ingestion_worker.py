"""
Ingestion Worker — Consumer для RabbitMQ → MongoDB.

Архітектура:
    RabbitMQ (comments.q) → Worker → MongoDB (comments_raw)

Обробка повідомлення:
    1. Десеріалізація JSON → MessageEnvelope
    2. Schema validation (version check)
    3. Idempotency check (message_id unique index)
    4. Insert → MongoDB
    5. ACK / NACK

Error handling:
    - Bad JSON / schema error → NACK (requeue=False) → DLQ
    - Duplicate message_id → ACK (skip, idempotent)
    - MongoDB timeout → NACK (requeue=True) → retry
    - Unknown error → NACK (requeue=False) → DLQ

Usage:
    python ingestion_worker.py

    Environment variables:
        RABBITMQ_URI      — amqp://guest:guest@rabbitmq:5672/
        MONGODB_URI       — mongodb://root:pass@mongo:27017/...
        RABBITMQ_QUEUE    — comments.q
        MONGO_COLLECTION  — comments_raw
"""

import asyncio
import json
import logging
import os
import signal
import sys
from typing import Optional

import aio_pika
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import DuplicateKeyError, ConnectionFailure, ServerSelectionTimeoutError

from models import MessageEnvelope

# ================================================================
# CONFIGURATION
# ================================================================

RABBITMQ_URI = os.getenv("RABBITMQ_URI", "amqp://guest:guest@rabbitmq:5672/")
MONGODB_URI = os.getenv(
    "MONGODB_URI",
    "mongodb://root:imnotthepassword@mongo:27017/social_mood_analyzer?authSource=admin",
)

# ── RabbitMQ topology (MUST match parser/rabbitmq_publisher.py) ──
RABBITMQ_EXCHANGE = os.getenv("RABBITMQ_EXCHANGE", "comments.x")
RABBITMQ_ROUTING_KEY = os.getenv("RABBITMQ_ROUTING_KEY", "comments.ingest")
RABBITMQ_QUEUE = os.getenv("RABBITMQ_QUEUE", "comments.q")

# DLX topology — derived from main names (same logic as publisher)
RABBITMQ_DLX_NAME = f"{RABBITMQ_EXCHANGE}.dlx"          # comments.x.dlx
RABBITMQ_DLX_ROUTING_KEY = os.getenv("RABBITMQ_DLX_ROUTING_KEY", "comments.dead")
RABBITMQ_DLQ_NAME = f"{RABBITMQ_QUEUE}.dlq"             # comments.q.dlq

MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "social_mood_analyzer")
MONGO_COLLECTION = os.getenv("MONGO_COLLECTION", "comments_raw")

# Retry / reconnect
RECONNECT_DELAY = 5          # секунд між спробами reconnect
MAX_RECONNECT_ATTEMPTS = 50  # ~4 хвилини, потім exit
PREFETCH_COUNT = 10           # скільки повідомлень брати одночасно

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
)
logger = logging.getLogger("ingestion_worker")


# ================================================================
# WORKER CLASS
# ================================================================

class IngestionWorker:
    """
    Async consumer: RabbitMQ → MongoDB.

    Lifecycle:
        worker = IngestionWorker()
        await worker.start()   # connect + consume (blocking)
        await worker.stop()    # graceful shutdown
    """

    def __init__(self):
        self._connection: Optional[aio_pika.abc.AbstractRobustConnection] = None
        self._channel: Optional[aio_pika.abc.AbstractChannel] = None
        self._queue: Optional[aio_pika.abc.AbstractQueue] = None
        self._mongo_client: Optional[AsyncIOMotorClient] = None
        self._collection = None
        self._should_stop = False

        # Stats
        self._processed = 0
        self._duplicates = 0
        self._errors = 0

    # ============================================================
    # LIFECYCLE
    # ============================================================

    async def start(self) -> None:
        """Підключається до RabbitMQ + MongoDB і починає consume."""
        await self._connect_mongodb()
        await self._ensure_indexes()
        await self._connect_rabbitmq()
        await self._consume()

    async def stop(self) -> None:
        """Graceful shutdown."""
        logger.info(
            "Stopping worker. Stats: processed=%d, duplicates=%d, errors=%d",
            self._processed, self._duplicates, self._errors,
        )
        self._should_stop = True

        if self._channel and not self._channel.is_closed:
            await self._channel.close()
        if self._connection and not self._connection.is_closed:
            await self._connection.close()
        if self._mongo_client:
            self._mongo_client.close()

    # ============================================================
    # MONGODB CONNECTION
    # ============================================================

    async def _connect_mongodb(self) -> None:
        """Підключається до MongoDB і перевіряє connectivity."""
        logger.info("Connecting to MongoDB...")
        self._mongo_client = AsyncIOMotorClient(
            MONGODB_URI,
            serverSelectionTimeoutMS=10_000,
        )

        # Перевірка з'єднання
        try:
            await self._mongo_client.admin.command("ping")
        except (ConnectionFailure, ServerSelectionTimeoutError) as exc:
            logger.error("MongoDB connection failed: %s", exc)
            raise SystemExit(1) from exc

        db = self._mongo_client[MONGO_DB_NAME]
        self._collection = db[MONGO_COLLECTION]
        logger.info("MongoDB connected: %s/%s", MONGO_DB_NAME, MONGO_COLLECTION)

    async def _ensure_indexes(self) -> None:
        """
        Створює indexes для idempotency та пошуку.

        Idempotency strategy:
            - Primary: unique compound index на (source, platform_comment_id)
              Це бізнес-ключ — один коментар з YouTube/Facebook завжди унікальний.
            - Secondary: unique index на message_id (backward compatibility + додатковий захист)
        """
        # Compound unique index — основний захист від дублів
        await self._collection.create_index(
            [("source", 1), ("metadata.platform_comment_id", 1)],
            unique=True,
            name="idx_source_platform_comment_unique",
            partialFilterExpression={"metadata.platform_comment_id": {"$ne": ""}},
        )
        # message_id unique index (backward compat)
        await self._collection.create_index(
            "message_id",
            unique=True,
            name="idx_message_id_unique",
        )
        # Index для пошуку по source + search_query
        await self._collection.create_index(
            [("source", 1), ("search_query", 1)],
            name="idx_source_query",
        )
        # Index для пошуку по часу публікації
        await self._collection.create_index(
            "published_at",
            name="idx_published_at",
        )
        logger.info("MongoDB indexes ensured")

    # ============================================================
    # RABBITMQ CONNECTION
    # ============================================================

    async def _connect_rabbitmq(self) -> None:
        """Підключається до RabbitMQ з retry та оголошує повну topology."""
        for attempt in range(1, MAX_RECONNECT_ATTEMPTS + 1):
            try:
                logger.info(
                    "Connecting to RabbitMQ (attempt %d/%d)...",
                    attempt, MAX_RECONNECT_ATTEMPTS,
                )
                self._connection = await aio_pika.connect_robust(RABBITMQ_URI)
                self._channel = await self._connection.channel()
                await self._channel.set_qos(prefetch_count=PREFETCH_COUNT)

                # Worker оголошує ПОВНУ topology (DLX + DLQ + main queue).
                # Idempotent — якщо parser вже створив, declare просто верифікує.
                # Якщо worker стартує першим — topology буде готова.
                await self._declare_topology()

                logger.info("RabbitMQ connected, consuming from '%s'", RABBITMQ_QUEUE)
                return

            except Exception as exc:
                logger.warning(
                    "RabbitMQ connection attempt %d failed: %s", attempt, exc,
                )
                if attempt < MAX_RECONNECT_ATTEMPTS:
                    await asyncio.sleep(RECONNECT_DELAY)

        logger.error("Failed to connect to RabbitMQ after %d attempts", MAX_RECONNECT_ATTEMPTS)
        raise SystemExit(1)

    async def _declare_topology(self) -> None:
        """
        Оголошує повну RabbitMQ topology (DLX → DLQ, main exchange → main queue).

        Ідентична topology що і в parser/rabbitmq_publisher.py.
        Обидві сторони (producer і consumer) оголошують однакову topology —
        хто стартує першим, той і створює. Другий верифікує.
        """
        assert self._channel is not None

        # ── 1. Dead Letter Exchange + Dead Letter Queue ───────
        dlx = await self._channel.declare_exchange(
            RABBITMQ_DLX_NAME,
            aio_pika.ExchangeType.DIRECT,
            durable=True,
        )
        dlq = await self._channel.declare_queue(
            RABBITMQ_DLQ_NAME,
            durable=True,
        )
        await dlq.bind(dlx, routing_key=RABBITMQ_DLX_ROUTING_KEY)

        # ── 2. Main Exchange ──────────────────────────────────
        exchange = await self._channel.declare_exchange(
            RABBITMQ_EXCHANGE,
            aio_pika.ExchangeType.DIRECT,
            durable=True,
        )

        # ── 3. Main Queue (з DLX) ────────────────────────────
        self._queue = await self._channel.declare_queue(
            RABBITMQ_QUEUE,
            durable=True,
            arguments={
                "x-dead-letter-exchange": RABBITMQ_DLX_NAME,
                "x-dead-letter-routing-key": RABBITMQ_DLX_ROUTING_KEY,
            },
        )
        await self._queue.bind(exchange, routing_key=RABBITMQ_ROUTING_KEY)

        logger.info(
            "Topology declared: %s → %s (DLX: %s → %s)",
            RABBITMQ_EXCHANGE, RABBITMQ_QUEUE,
            RABBITMQ_DLX_NAME, RABBITMQ_DLQ_NAME,
        )

    # ============================================================
    # CONSUME LOOP
    # ============================================================

    async def _consume(self) -> None:
        """Основний consume loop. Блокує до shutdown."""
        assert self._queue is not None

        async with self._queue.iterator() as queue_iter:
            async for message in queue_iter:
                if self._should_stop:
                    break
                await self._process_message(message)

    # ============================================================
    # MESSAGE PROCESSING
    # ============================================================

    async def _process_message(self, message: aio_pika.abc.AbstractIncomingMessage) -> None:
        """
        Обробляє одне повідомлення.

        Flow:
            1. Parse JSON
            2. Validate schema
            3. Idempotency check (insert with unique index)
            4. ACK on success / duplicate
            5. NACK on error
        """
        msg_id = message.message_id or "unknown"

        try:
            # ── 1. Десеріалізація ─────────────────────────────
            try:
                raw = json.loads(message.body)
            except (json.JSONDecodeError, UnicodeDecodeError) as exc:
                logger.error("Bad JSON in message %s: %s", msg_id, exc)
                await message.nack(requeue=False)  # → DLQ
                self._errors += 1
                return

            # ── 2. Schema validation ──────────────────────────
            try:
                envelope = MessageEnvelope(**raw)
            except Exception as exc:
                logger.error("Schema validation failed for %s: %s", msg_id, exc)
                await message.nack(requeue=False)  # → DLQ
                self._errors += 1
                return

            validation_error = envelope.validate_schema()
            if validation_error:
                logger.error("Invalid envelope %s: %s", msg_id, validation_error)
                await message.nack(requeue=False)  # → DLQ
                self._errors += 1
                return

            # ── 3. Upsert → MongoDB ──────────────────────────
            doc = envelope.to_mongo_document()

            try:
                # Upsert by business key: оновлює коментар якщо він вже існує
                # (наприклад, like_count міг змінитись), або вставляє новий.
                filter_key = {"message_id": envelope.message_id}
                result = await self._collection.update_one(
                    filter_key,
                    {
                        "$set": doc,
                        "$setOnInsert": {"first_seen_at": doc.get("ingested_at", "")},
                    },
                    upsert=True,
                )

                if result.upserted_id:
                    self._processed += 1
                else:
                    self._duplicates += 1
                    logger.debug("Updated existing message_id=%s", envelope.message_id)

                if (self._processed + self._duplicates) % 100 == 0:
                    logger.info(
                        "Progress: %d new, %d updated, %d errors",
                        self._processed, self._duplicates, self._errors,
                    )

            except DuplicateKeyError:
                # Race condition safety — два воркери одночасно
                self._duplicates += 1
                logger.debug("Duplicate message_id=%s, skipping", envelope.message_id)

            # ── 4. ACK (success або duplicate) ────────────────
            await message.ack()

        except (ConnectionFailure, ServerSelectionTimeoutError) as exc:
            # MongoDB тимчасово недоступна → requeue
            logger.warning("MongoDB error for %s, requeuing: %s", msg_id, exc)
            await message.nack(requeue=True)
            self._errors += 1

        except Exception as exc:
            # Невідома помилка → DLQ (не requeue, бо може loop)
            logger.error("Unexpected error for %s: %s", msg_id, exc, exc_info=True)
            await message.nack(requeue=False)
            self._errors += 1


# ================================================================
# ENTRYPOINT
# ================================================================

async def main() -> None:
    """Запуск worker з graceful shutdown через SIGINT/SIGTERM."""
    worker = IngestionWorker()

    loop = asyncio.get_event_loop()

    def handle_signal():
        logger.info("Received shutdown signal")
        loop.create_task(worker.stop())

    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, handle_signal)

    try:
        await worker.start()
    except SystemExit:
        raise
    except Exception as exc:
        logger.error("Worker crashed: %s", exc, exc_info=True)
        await worker.stop()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())