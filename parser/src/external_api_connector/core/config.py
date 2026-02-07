"""
Централізована конфігурація через Pydantic Settings.
Єдине джерело правди для всіх env-змінних.
"""

from functools import lru_cache
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """
    Конфігурація сервісу. Всі значення читаються з .env або environment variables.
    """

    # === YouTube API ===
    youtube_api_key: str = Field(..., description="YouTube Data API v3 key")

    # === RapidAPI (Facebook, Instagram, TikTok) ===
    rapidapi_key: str = Field(default="", description="RapidAPI key for social platforms")

    # === RabbitMQ ===
    rabbitmq_uri: str = Field(
        default="amqp://guest:guest@rabbitmq:5672/",
        description="RabbitMQ connection URI"
    )
    rabbitmq_exchange: str = Field(default="comments.x", description="Exchange name")
    rabbitmq_routing_key: str = Field(default="comments.ingest", description="Routing key")
    rabbitmq_queue: str = Field(default="comments.q", description="Queue name")

    # === MongoDB ===
    mongodb_uri: str = Field(
        default="mongodb://root:imnotthepassword@mongo:27017/social_mood_analyzer?authSource=admin",
        description="MongoDB connection URI"
    )

    # === HTTP Client ===
    http_timeout: float = Field(default=15.0, ge=1.0, le=120.0, description="HTTP timeout (seconds)")

    # === Application ===
    environment: str = Field(default="development")
    log_level: str = Field(default="info", pattern="^(debug|info|warning|error|critical)$")
    app_host: str = Field(default="0.0.0.0")
    app_port: int = Field(default=8000, ge=1024, le=65535)

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    Кешований singleton для Settings.
    Використовувати через FastAPI Depends або прямий виклик.
    """
    return Settings()
