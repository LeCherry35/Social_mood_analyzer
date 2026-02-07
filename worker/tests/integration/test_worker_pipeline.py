"""
Phase 5.2 — Worker integration tests: RabbitMQ → MongoDB pipeline.

Потребує:
    docker compose up -d rabbitmq mongo

Запуск:
    INTEGRATION=1 pytest worker/tests/integration/ -v -m integration

Тестуємо:
    1. Valid envelope → inserted to MongoDB
    2. Idempotency: same message_id twice → 1 doc
    3. Bad JSON → nack(requeue=False) → DLQ
    4. Invalid schema_version → nack → DLQ
    5. MongoDB indexes: unique on message_id
"""

import asyncio
import json
import os
import uuid

import pytest
import aio_pika
from motor.motor_asyncio import AsyncIOMotorClient

# Worker models (standalone)
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from models import MessageEnvelope, CommentContent, CommentMetadata
from ingestion_worker import (
    IngestionWorker,
    RABBITMQ_EXCHANGE,
    RABBITMQ_ROUTING_KEY,
    RABBITMQ_QUEUE,
    RABBITMQ_DLX_NAME,
    RABBITMQ_DLX_ROUTING_KEY,
    RABBITMQ_DLQ_NAME,
)

pytestmark = pytest.mark.integration

RABBITMQ_URI = os.getenv("RABBITMQ_URI", "amqp://guest:guest@localhost:5672/")
MONGODB_URI = os.getenv(
    "MONGODB_URI",
    "mongodb://root:imnotthepassword@localhost:27017/social_mood_analyzer_test?authSource=admin",
)
MONGO_DB_NAME = "social_mood_analyzer_test"
MONGO_COLLECTION = "comments_raw_test"


# ================================================================
# Helpers
# ================================================================

def _make_envelope_json(**overrides):
    """Створює валідний JSON envelope для публікації у RabbitMQ."""
    defaults = dict(
        message_id=str(uuid.uuid4()),
        schema_version="1.0.0",
        source="youtube",
        link="https://youtube.com/watch?v=int_test",
        published_at="2026-01-15T10:00:00Z",
        collected_at="2026-01-15T10:05:00Z",
        search_query="integration test",
        content={"text": "Integration test comment", "author": "TestUser", "like_count": 0},
        metadata={"author_display_name": "TestUser", "video_id": "int_test"},
        is_reply=False,
        reply_depth=0,
    )
    defaults.update(overrides)
    return json.dumps(defaults).encode("utf-8")


async def _publish_to_queue(uri: str, body: bytes, message_id: str = ""):
    """Публікує повідомлення напряму у RabbitMQ queue."""
    connection = await aio_pika.connect_robust(uri)
    channel = await connection.channel()

    # Declare topology (same as worker)
    dlx = await channel.declare_exchange(RABBITMQ_DLX_NAME, aio_pika.ExchangeType.DIRECT, durable=True)
    dlq = await channel.declare_queue(RABBITMQ_DLQ_NAME, durable=True)
    await dlq.bind(dlx, routing_key=RABBITMQ_DLX_ROUTING_KEY)

    exchange = await channel.declare_exchange(RABBITMQ_EXCHANGE, aio_pika.ExchangeType.DIRECT, durable=True)
    queue = await channel.declare_queue(
        RABBITMQ_QUEUE, durable=True,
        arguments={
            "x-dead-letter-exchange": RABBITMQ_DLX_NAME,
            "x-dead-letter-routing-key": RABBITMQ_DLX_ROUTING_KEY,
        },
    )
    await queue.bind(exchange, routing_key=RABBITMQ_ROUTING_KEY)

    msg = aio_pika.Message(
        body=body,
        content_type="application/json",
        delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        message_id=message_id,
    )
    await exchange.publish(msg, routing_key=RABBITMQ_ROUTING_KEY)
    await connection.close()


async def _get_queue_count(uri: str, queue_name: str) -> int:
    """Повертає кількість повідомлень у черзі."""
    connection = await aio_pika.connect_robust(uri)
    channel = await connection.channel()
    queue = await channel.declare_queue(queue_name, durable=True, passive=True)
    count = queue.declaration_result.message_count
    await connection.close()
    return count


async def _purge_queue(uri: str, queue_name: str):
    """Очищає чергу."""
    try:
        connection = await aio_pika.connect_robust(uri)
        channel = await connection.channel()
        queue = await channel.declare_queue(queue_name, durable=True, passive=True)
        await queue.purge()
        await connection.close()
    except Exception:
        pass  # Queue may not exist yet


# ================================================================
# Fixtures
# ================================================================

@pytest.fixture
async def clean_state():
    """Очищає MongoDB collection і RabbitMQ queues перед тестом."""
    # MongoDB
    client = AsyncIOMotorClient(MONGODB_URI)
    db = client[MONGO_DB_NAME]
    await db[MONGO_COLLECTION].drop()
    client.close()

    # RabbitMQ
    await _purge_queue(RABBITMQ_URI, RABBITMQ_QUEUE)
    await _purge_queue(RABBITMQ_URI, RABBITMQ_DLQ_NAME)

    yield

    # Cleanup after
    client = AsyncIOMotorClient(MONGODB_URI)
    db = client[MONGO_DB_NAME]
    await db[MONGO_COLLECTION].drop()
    client.close()


@pytest.fixture
def mongo_collection():
    """Доступ до тестової MongoDB collection."""
    client = AsyncIOMotorClient(MONGODB_URI)
    db = client[MONGO_DB_NAME]
    coll = db[MONGO_COLLECTION]
    yield coll
    client.close()


async def _run_worker_briefly(seconds: float = 2.0):
    """Запускає worker на кілька секунд для обробки повідомлень."""
    worker = IngestionWorker()

    # Override config для тестової MongoDB
    os.environ["MONGODB_URI"] = MONGODB_URI
    os.environ["MONGO_DB_NAME"] = MONGO_DB_NAME
    os.environ["MONGO_COLLECTION"] = MONGO_COLLECTION

    async def timed_start():
        try:
            await worker.start()
        except asyncio.CancelledError:
            pass

    task = asyncio.create_task(timed_start())
    await asyncio.sleep(seconds)
    await worker.stop()
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass
    return worker


# ================================================================
# Tests
# ================================================================

@pytest.mark.integration
class TestValidMessagePipeline:

    @pytest.mark.asyncio
    async def test_valid_envelope_inserted(self, clean_state, mongo_collection):
        """Valid JSON → worker → MongoDB document."""
        msg_id = str(uuid.uuid4())
        body = _make_envelope_json(message_id=msg_id)

        await _publish_to_queue(RABBITMQ_URI, body, message_id=msg_id)
        worker = await _run_worker_briefly(3.0)

        doc = await mongo_collection.find_one({"message_id": msg_id})
        assert doc is not None
        assert doc["message_id"] == msg_id
        assert doc["source"] == "youtube"
        assert doc["content"]["text"] == "Integration test comment"
        assert "ingested_at" in doc
        assert worker._processed >= 1


@pytest.mark.integration
class TestIdempotency:

    @pytest.mark.asyncio
    async def test_duplicate_message_id(self, clean_state, mongo_collection):
        """Same message_id двічі → 1 document у MongoDB."""
        msg_id = str(uuid.uuid4())
        body = _make_envelope_json(message_id=msg_id)

        await _publish_to_queue(RABBITMQ_URI, body, message_id=msg_id)
        await _publish_to_queue(RABBITMQ_URI, body, message_id=msg_id)

        worker = await _run_worker_briefly(3.0)

        count = await mongo_collection.count_documents({"message_id": msg_id})
        assert count == 1
        assert worker._duplicates >= 1


@pytest.mark.integration
class TestBadMessages:

    @pytest.mark.asyncio
    async def test_bad_json_to_dlq(self, clean_state):
        """Не-JSON → nack(requeue=False) → DLQ."""
        await _publish_to_queue(
            RABBITMQ_URI,
            b"this is not json {{{",
            message_id="bad-json",
        )

        worker = await _run_worker_briefly(3.0)

        dlq_count = await _get_queue_count(RABBITMQ_URI, RABBITMQ_DLQ_NAME)
        assert dlq_count >= 1
        assert worker._errors >= 1

    @pytest.mark.asyncio
    async def test_invalid_schema_to_dlq(self, clean_state):
        """Schema version 2.0.0 → validate_schema error → DLQ."""
        body = _make_envelope_json(schema_version="2.0.0")

        await _publish_to_queue(RABBITMQ_URI, body, message_id="bad-schema")

        worker = await _run_worker_briefly(3.0)

        dlq_count = await _get_queue_count(RABBITMQ_URI, RABBITMQ_DLQ_NAME)
        assert dlq_count >= 1
        assert worker._errors >= 1

    @pytest.mark.asyncio
    async def test_empty_text_to_dlq(self, clean_state):
        """Empty content.text → validate_schema error → DLQ."""
        body = _make_envelope_json(
            content={"text": "", "author": "A", "like_count": 0},
        )
        await _publish_to_queue(RABBITMQ_URI, body, message_id="empty-text")

        worker = await _run_worker_briefly(3.0)

        dlq_count = await _get_queue_count(RABBITMQ_URI, RABBITMQ_DLQ_NAME)
        assert dlq_count >= 1


@pytest.mark.integration
class TestMongoDBIndexes:

    @pytest.mark.asyncio
    async def test_unique_index_created(self, clean_state, mongo_collection):
        """Worker створює unique index на message_id."""
        # Run worker briefly to create indexes
        await _run_worker_briefly(2.0)

        indexes = await mongo_collection.index_information()
        # Шукаємо index з message_id
        found = False
        for idx_name, idx_info in indexes.items():
            keys = [k for k, _ in idx_info.get("key", [])]
            if "message_id" in keys and idx_info.get("unique"):
                found = True
                break
        assert found, f"Unique index on message_id not found. Indexes: {list(indexes.keys())}"
