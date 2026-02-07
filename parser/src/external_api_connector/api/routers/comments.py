"""
Unified Comments Router — головний endpoint системи.

POST /comments/collect — збір коментарів з будь-якої платформи + опційна публікація у RabbitMQ.

Це єдиний endpoint що реалізує повний сценарій:
    query → search → threads → replies → envelopes → (optional) RabbitMQ
"""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from external_api_connector.api.dependencies import (
    get_aggregator,
    get_message_factory,
    get_publisher,
)
from external_api_connector.core.exceptions import ValidationError, APIClientError
from external_api_connector.services.aggregator import Aggregator
from external_api_connector.infrastructure.messaging.message_factory import MessageFactory
from external_api_connector.infrastructure.messaging.rabbitmq_publisher import (
    RabbitMQPublisher,
)

logger = logging.getLogger(__name__)

router = APIRouter()


# ============================================================
# REQUEST / RESPONSE MODELS
# ============================================================

class CollectRequest(BaseModel):
    """Тіло запиту для збору коментарів."""
    source: str = Field(
        ...,
        pattern="^(youtube|facebook)$",
        description="Платформа: youtube | facebook",
    )
    query: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Пошуковий запит",
    )
    top_k: int = Field(
        default=5,
        ge=1,
        le=50,
        description="Кількість відео/постів для аналізу",
    )
    max_threads_per_video: int = Field(
        default=20,
        ge=1,
        le=500,
        description="Максимум comment threads з кожного відео (YouTube)",
    )
    max_comments: int = Field(
        default=50,
        ge=1,
        le=100,
        description="Максимум коментарів на пост (Facebook)",
    )
    comment_order: str = Field(
        default="time",
        pattern="^(time|relevance)$",
        description="Сортування коментарів",
    )
    search_order: str = Field(
        default="relevance",
        pattern="^(relevance|date|viewCount|rating|title)$",
        description="Сортування пошуку",
    )
    fetch_all_replies: bool = Field(
        default=True,
        description="Довантажувати ВСІ replies (YouTube)",
    )
    published_after: Optional[str] = Field(
        default=None,
        description="Фільтр початку періоду (ISO 8601 або YYYY-MM-DD)",
    )
    published_before: Optional[str] = Field(
        default=None,
        description="Фільтр кінця періоду (ISO 8601 або YYYY-MM-DD)",
    )
    publish_to_rabbitmq: bool = Field(
        default=False,
        description="Опублікувати у RabbitMQ після збору",
    )


class CollectResponse(BaseModel):
    """Відповідь на запит збору коментарів."""
    query: str
    source: str
    items_analyzed: int = 0
    total_comments: int = 0
    errors: list[str] = Field(default_factory=list)

    # RabbitMQ publish stats (тільки якщо publish_to_rabbitmq=True)
    rabbitmq_published: Optional[int] = None
    rabbitmq_failed: Optional[int] = None

    # Дані (повертаються завжди)
    messages: list = Field(default_factory=list)


# ============================================================
# ENDPOINTS
# ============================================================

@router.post(
    "/collect",
    response_model=CollectResponse,
    summary="Збір коментарів з соціальної платформи",
    description="""
**Головний endpoint системи.**

Повний pipeline:
1. Пошук відео/постів за запитом
2. Збір ВСІХ comment threads (з пагінацією)
3. Збір ВСІХ replies (YouTube: через comments.list)
4. Трансформація у уніфікований MessageEnvelope формат
5. (Опційно) Публікація у RabbitMQ

**Приклад:**
```json
{
    "source": "youtube",
    "query": "ukraine news",
    "top_k": 3,
    "max_threads_per_video": 50,
    "fetch_all_replies": true,
    "publish_to_rabbitmq": true
}
```
""",
)
async def collect_comments(
    request: CollectRequest,
    aggregator: Aggregator = Depends(get_aggregator),
    factory: MessageFactory = Depends(get_message_factory),
    publisher: Optional[RabbitMQPublisher] = Depends(get_publisher),
):
    """Збір коментарів з платформи + опційна публікація у RabbitMQ."""

    # ── 1. Збір ───────────────────────────────────────────────
    try:
        result = await aggregator.collect(
            source=request.source,
            query=request.query,
            top_k=request.top_k,
            max_threads_per_video=request.max_threads_per_video,
            max_comments=request.max_comments,
            comment_order=request.comment_order,
            search_order=request.search_order,
            fetch_all_replies=request.fetch_all_replies,
            published_after=request.published_after,
            published_before=request.published_before,
        )
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=exc.message)
    except APIClientError as exc:
        raise HTTPException(status_code=exc.status_code or 502, detail=exc.message)

    # ── 2. Опційна публікація у RabbitMQ ──────────────────────
    rabbitmq_published: Optional[int] = None
    rabbitmq_failed: Optional[int] = None

    if request.publish_to_rabbitmq and result.messages:
        if not publisher:
            result.errors.append(
                "RabbitMQ publisher not available — messages collected but not published"
            )
            logger.warning("publish_to_rabbitmq=True but publisher is None")
        else:
            prepared = factory.prepare_from_result(result)
            stats = await publisher.publish_batch(prepared)
            rabbitmq_published = stats.published
            rabbitmq_failed = stats.failed
            if stats.errors:
                result.errors.extend(stats.errors)

    # ── 3. Response ───────────────────────────────────────────
    return CollectResponse(
        query=result.query,
        source=result.source,
        items_analyzed=result.items_analyzed,
        total_comments=result.total_comments,
        errors=result.errors,
        rabbitmq_published=rabbitmq_published,
        rabbitmq_failed=rabbitmq_failed,
        messages=[m.model_dump() for m in result.messages],
    )


@router.get(
    "/sources",
    summary="Список доступних платформ",
)
async def list_sources(
    aggregator: Aggregator = Depends(get_aggregator),
):
    """Повертає список платформ з активними API ключами."""
    return {
        "sources": aggregator.supported_sources,
    }
