"""
Message Factory — серіалізація MessageEnvelope для RabbitMQ.

Відповідальність:
    - MessageEnvelope → bytes (JSON UTF-8)
    - Формування AMQP properties (headers, delivery_mode, content_type)
    - Batch серіалізація для CollectionResult

НЕ відповідальний за:
    - З'єднання з RabbitMQ (це publisher)
    - Бізнес-логіку збору (це aggregator)

Чому окремий файл:
    Якщо завтра формат зміниться (JSON → Protobuf, MessagePack),
    змінюється тільки цей файл.
"""

import logging
from dataclasses import dataclass, field
from typing import Dict, Any, List

from external_api_connector.models.rabbitmq import MessageEnvelope, CollectionResult

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class PreparedMessage:
    """
    Повідомлення готове до публікації у RabbitMQ.

    Attributes:
        body: Серіалізоване тіло (bytes)
        headers: AMQP headers для routing/filtering
        message_id: Ідемпотентний ключ (з MessageEnvelope.message_id)
        routing_key: Routing key (можна override per-message)
    """
    body: bytes
    headers: Dict[str, Any] = field(default_factory=dict)
    message_id: str = ""
    routing_key: str = ""


class MessageFactory:
    """
    Фабрика для підготовки повідомлень до публікації.

    Серіалізує MessageEnvelope у JSON bytes з AMQP metadata.
    """

    def __init__(self, default_routing_key: str = "comments.ingest"):
        self._default_routing_key = default_routing_key

    def prepare(
        self,
        envelope: MessageEnvelope,
        routing_key: str | None = None,
    ) -> PreparedMessage:
        """
        Серіалізує один MessageEnvelope.

        Args:
            envelope: Повідомлення для серіалізації
            routing_key: Override routing key (або default)

        Returns:
            PreparedMessage готовий для publisher
        """
        body = envelope.model_dump_json().encode("utf-8")

        headers = {
            "schema_version": envelope.schema_version,
            "source": envelope.source,
            "is_reply": envelope.is_reply,
        }

        return PreparedMessage(
            body=body,
            headers=headers,
            message_id=envelope.message_id,
            routing_key=routing_key or self._default_routing_key,
        )

    def prepare_batch(
        self,
        envelopes: List[MessageEnvelope],
        routing_key: str | None = None,
    ) -> List[PreparedMessage]:
        """
        Серіалізує список MessageEnvelope.

        Args:
            envelopes: Список повідомлень
            routing_key: Override routing key для всіх

        Returns:
            Список PreparedMessage
        """
        prepared = []
        for envelope in envelopes:
            try:
                prepared.append(self.prepare(envelope, routing_key))
            except Exception as exc:
                logger.error(
                    "Failed to serialize envelope %s: %s",
                    envelope.message_id, exc,
                )
                # Пропускаємо зламане повідомлення, не ламаємо весь batch
                continue

        return prepared

    def prepare_from_result(
        self,
        result: CollectionResult,
        routing_key: str | None = None,
    ) -> List[PreparedMessage]:
        """
        Серіалізує всі повідомлення з CollectionResult.

        Convenience method для типового use case:
            aggregator.collect() → message_factory.prepare_from_result() → publisher.publish_batch()
        """
        return self.prepare_batch(result.messages, routing_key)
