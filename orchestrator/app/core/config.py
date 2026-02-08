from pathlib import Path

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    # LLM
    INFERENCE_API_KEY: str | None = None

    # RabbitMQ
    RABBITMQ_URI: str | None = None
    RABBITMQ_PREFETCH: int = 16

    # Main exchange/queue/bindings
    RABBITMQ_EXCHANGE: str = "comments.exchange"
    RABBITMQ_EXCHANGE_TYPE: str = "direct"  # direct, topic, etc.
    RABBITMQ_QUEUE: str = "comments.chunks.q"
    RABBITMQ_ROUTING_KEY: str = "comments.chunks.q"

    # DLX/DLQ
    RABBITMQ_DLQ_EXCHANGE: str = "comments.dlx"
    RABBITMQ_DLQ: str = "comments.chunks.dlq"
    RABBITMQ_DLQ_ROUTING_KEY: str = "comments.chunks.dlq"

    # MongoDB
    MONGODB_URI: str | None = None
    MONGODB_DATABASE: str = "social_mood_analyzer"
    MONGODB_ANALYTICS_COLLECTION: str = "analytics"
    MONGODB_SOURCES_COLLECTION: str = "sources"

    # Agents
    AGENTS_BASE_URL: str = "http://agents:8000/"
    TOPIC_AGENT: str = "topic"
    GEO_LANGUAGE_AGENT: str = "geo_language"
    CONTEXT_MOOD_AGENT: str = "context_mood"
    EMOTION_AGENT: str = "emotion"
    STANCE_AGENT: str = "stance"
    POLARIZATION_AGENT: str = "polarization"
    AFFECTIVE_DIMENSIONS_AGENT: str = "affective_dimensions"
    COMPETITIVE_AGENT: str = "competitive"

    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8"
    )

    @model_validator(mode="after")
    def check_required_fields(self):
        required_fields = ["INFERENCE_API_KEY", "RABBITMQ_URI", "MONGODB_URI"]
        missing = [
            field for field in required_fields
            if not getattr(self, field) or not str(getattr(self, field)).strip()
        ]
        if missing:
            raise ValueError(
                f"The following environment variables are required and must not be empty: "
                f"{', '.join(missing)}"
            )
        return self


settings = Settings()