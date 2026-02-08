from typing import List, Dict
from uuid import uuid4

from app.core.config import settings


def get_uuid() -> str:
    """Generate a UUID4 string"""
    return str(uuid4())


async def llm_call(
        llm_client,
        messages: List[Dict[str, str]],
        model = settings.MODEL,
        max_tokens: int = 1000
) -> str:
    result = await llm_client.messages.create(
        model=model,
        max_tokens=max_tokens,
        messages=messages,
    )
    return result.content[0].text
