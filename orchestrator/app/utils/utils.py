import json
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from aio_pika.abc import AbstractIncomingMessage

from app.core import logger


def utc_now_iso() -> str:
    # Returns current UTC time in ISO 8601 format
    return datetime.now(timezone.utc).isoformat()


async def parse_message_body(message: AbstractIncomingMessage) -> Optional[Dict[str, Any]]:
    # Parse message body as JSON; return None if invalid
    try:
        body = message.body.decode("utf-8")
        payload = json.loads(body)
        if isinstance(payload, dict):
            return payload
        # If message is not an object, wrap into a dict
        return {"value": payload}
    except Exception as e:
        logger.error(f"Failed to parse message: {e}")
        return None