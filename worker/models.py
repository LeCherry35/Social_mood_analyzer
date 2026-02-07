"""
Моделі повідомлень для Ingestion Worker.

Standalone копія MessageEnvelope — worker НЕ залежить від parser package.
Це окремий мікросервіс зі своїм Docker image.

Контракт: серіалізація в parser (MessageFactory) → десеріалізація тут.
Версія schema_version повинна збігатись.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


SUPPORTED_SCHEMA_VERSIONS = {"1.0.0"}


class CommentContent(BaseModel):
    """Контент коментаря."""
    text: str = ""
    author: str = "Unknown"
    like_count: int = 0


class CommentMetadata(BaseModel):
    """Метадані коментаря (platform-specific)."""
    author_display_name: str = "Unknown"
    author_channel_url: str = ""
    author_channel_id: str = ""
    channel_id: str = ""
    video_id: str = ""
    platform_comment_id: str = ""
    parent_comment_id: str = ""
    extra: Dict[str, Any] = Field(default_factory=dict)


class MessageEnvelope(BaseModel):
    """
    Уніфікований конверт повідомлення.

    Дзеркало parser/models/rabbitmq.py::MessageEnvelope.
    При зміні schema — оновити обидва файли + schema_version.
    """
    message_id: str
    schema_version: str = "1.0.0"

    source: str
    link: str = ""

    published_at: str = ""
    collected_at: str = ""

    search_query: str = ""

    metadata: CommentMetadata = Field(default_factory=CommentMetadata)
    content: CommentContent = Field(default_factory=CommentContent)

    is_reply: bool = False
    reply_depth: int = 0

    def to_mongo_document(self) -> Dict[str, Any]:
        """
        Конвертує envelope у MongoDB document.

        Додає:
            - _id: не ставимо (MongoDB згенерує ObjectId)
            - message_id: для unique index (idempotency)
            - ingested_at: час вставки у MongoDB
        """
        doc = self.model_dump()
        doc["ingested_at"] = datetime.now(timezone.utc).isoformat() + "Z"
        return doc

    def validate_schema(self) -> Optional[str]:
        """
        Перевіряє schema_version.

        Returns:
            None якщо валідна, str з помилкою якщо ні.
        """
        if self.schema_version not in SUPPORTED_SCHEMA_VERSIONS:
            return (
                f"Unsupported schema_version '{self.schema_version}'. "
                f"Supported: {SUPPORTED_SCHEMA_VERSIONS}"
            )
        if not self.message_id:
            return "message_id is empty"
        if not self.source:
            return "source is empty"
        if not self.content.text:
            return "content.text is empty"
        return None
