# uv run python -m pytest tests/integration -v
import asyncio
import json
import pytest
import aio_pika

from collector_service.core.config import Settings
from collector_service.messaging.publisher import RabbitPublisher


@pytest.mark.asyncio
async def test_publish_and_consume_roundtrip(set_test_env):
    s = Settings()
    pub = RabbitPublisher(s)
    await pub.connect()

    payload = {"hello": "world"}
    await pub.publish(json.dumps(payload).encode("utf-8"))

    # consume 1 msg back
    conn = await aio_pika.connect_robust(s.rabbitmq_url)
    ch = await conn.channel()
    queue = await ch.get_queue(s.rabbitmq_queue, ensure=True)

    msg = await queue.get(timeout=5)
    assert msg is not None
    async with msg.process():
        data = json.loads(msg.body.decode("utf-8"))
        assert data["hello"] == "world"

    await ch.close()
    await conn.close()
    await pub.close()
