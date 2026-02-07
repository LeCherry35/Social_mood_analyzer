"""
Моделі повідомлень для RabbitMQ.

MessageEnvelope — єдиний формат для всіх соціальних платформ.
Версіонований, ідемпотентний (message_id = deterministic UUID5 від source + platform_comment_id).
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List
from pydantic import BaseModel, Field, model_validator


# Namespace UUID для генерації детерміністичних message_id.
# UUID5(namespace, name) завжди повертає один і той самий UUID для однакового name.
_NAMESPACE_COMMENTS = uuid.UUID("a1b2c3d4-e5f6-7890-abcd-ef1234567890")


def generate_deterministic_id(source: str, platform_comment_id: str) -> str:
    """
    Генерує детерміністичний message_id на основі бізнес-ключа.

    UUID5(namespace, "youtube:UgxAbCdEf123") → завжди однаковий результат
    для одного і того ж коментаря, незалежно від кількості збирань.

    Fallback: якщо platform_comment_id порожній — uuid4() (legacy behavior).
    """
    if not platform_comment_id:
        return str(uuid.uuid4())
    return str(uuid.uuid5(_NAMESPACE_COMMENTS, f"{source}:{platform_comment_id}"))


class CommentContent(BaseModel):
    """Контент одного коментаря."""
    text: str = Field(..., description="Текст коментаря")
    author: str = Field(default="Unknown", description="Автор коментаря")
    like_count: int = Field(default=0, ge=0, description="Кількість лайків")


class CommentMetadata(BaseModel):
    """
    Метадані коментаря, специфічні для платформи.
    Зберігаємо як Dict для гнучкості між платформами.
    """
    author_display_name: str = Field(default="Unknown")
    author_channel_url: str = Field(default="")
    author_channel_id: str = Field(default="")
    channel_id: str = Field(default="")
    video_id: str = Field(default="")
    platform_comment_id: str = Field(default="", description="Original ID коментаря на платформі")
    parent_comment_id: str = Field(default="", description="ID батьківського коментаря (для replies)")
    extra: Dict[str, Any] = Field(default_factory=dict, description="Додаткові platform-specific дані")


class MessageEnvelope(BaseModel):
    """
    Уніфікований конверт повідомлення для RabbitMQ.

    Контракт:
    - message_id: Ідемпотентний ключ (UUID5 від source + platform_comment_id).
      Детерміністичний — один коментар завжди отримує один message_id.
    - source: Платформа-джерело (youtube | facebook | instagram).
    - schema_version: Семантична версія формату для backward compatibility.
    - published_at: Час публікації коментаря на платформі (ISO 8601 UTC).
    - collected_at: Час збору коментаря нашою системою (ISO 8601 UTC).
    """

    # === Ідемпотентність ===
    message_id: str = Field(
        default="",
        description="Детерміністичний ID повідомлення (UUID5 від source + platform_comment_id)"
    )
    schema_version: str = Field(
        default="1.0.0",
        description="Версія схеми повідомлення"
    )

    # === Джерело ===
    source: str = Field(
        ...,
        pattern="^(youtube|facebook|instagram|tiktok)$",
        description="Платформа-джерело"
    )
    link: str = Field(..., description="URL до оригінального контенту")

    # === Часові мітки ===
    published_at: str = Field(
        default="",
        description="Час публікації коментаря (ISO 8601 UTC)"
    )
    collected_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        description="Час збору нашою системою (ISO 8601 UTC)"
    )

    # === Контекст запиту ===
    search_query: str = Field(default="", description="Пошуковий запит, що ініціював збір")

    # === Дані ===
    metadata: CommentMetadata = Field(default_factory=CommentMetadata)
    content: CommentContent

    # === Reply context ===
    is_reply: bool = Field(default=False, description="Чи є цей коментар відповіддю")
    reply_depth: int = Field(default=0, ge=0, description="Рівень вкладеності (0 = top-level)")

    @model_validator(mode="after")
    def _set_deterministic_message_id(self) -> "MessageEnvelope":
        """
        Якщо message_id не заданий явно — генерує детерміністичний UUID5
        на основі source + platform_comment_id.
        """
        if not self.message_id:
            self.message_id = generate_deterministic_id(
                source=self.source,
                platform_comment_id=self.metadata.platform_comment_id,
            )
        return self


class CollectionResult(BaseModel):
    """
    Результат збору коментарів з одного запиту.
    Використовується як відповідь API та як batch для RabbitMQ.
    """
    query: str
    source: str
    items_analyzed: int = Field(default=0, description="Кількість оброблених items (відео/постів)")
    total_comments: int = Field(default=0)
    messages: List[MessageEnvelope] = Field(default_factory=list)
    errors: List[str] = Field(default_factory=list, description="Non-fatal помилки під час збору")
    collected_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    )