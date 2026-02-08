from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # App
    app_env: str = Field(default="local", alias="APP_ENV")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    # RabbitMQ
    rabbitmq_url: str = Field(default="amqp://guest:guest@localhost:5672/", alias="RABBITMQ_URL")
    rabbitmq_exchange: str = Field(default="comments.exchange", alias="RABBITMQ_EXCHANGE")
    rabbitmq_queue: str = Field(default="comments.chunks.q", alias="RABBITMQ_QUEUE")
    rabbitmq_dlx: str = Field(default="comments.dlx", alias="RABBITMQ_DLX")
    rabbitmq_dlq: str = Field(default="comments.chunks.dlq", alias="RABBITMQ_DLQ")

    # Limits / resilience
    max_pages: int = Field(default=5, alias="MAX_PAGES")
    retry_max_attempts: int = Field(default=3, alias="RETRY_MAX_ATTEMPTS")
    retry_backoff_base_ms: int = Field(default=300, alias="RETRY_BACKOFF_BASE_MS")
    retry_backoff_max_ms: int = Field(default=4000, alias="RETRY_BACKOFF_MAX_MS")

    # Timeouts
    youtube_timeout_sec: int = Field(default=10, alias="YOUTUBE_TIMEOUT_SEC")
    facebook_timeout_sec: int = Field(default=12, alias="FACEBOOK_TIMEOUT_SEC")
    anthropic_timeout_sec: int = Field(default=20, alias="ANTHROPIC_TIMEOUT_SEC")
    
    # YouTube
    youtube_api_key: str = Field(default="", alias="YOUTUBE_API_KEY")
    youtube_base_url: str = Field(default="https://www.googleapis.com/youtube/v3", alias="YOUTUBE_BASE_URL")

    # Anonymization
    pii_salt: str = Field(default="CHANGE_ME", alias="PII_SALT")
    
    # Anthropic
    anthropic_api_key: str = Field(default="", alias="ANTHROPIC_API_KEY")
    anthropic_model: str = Field(default="claude-haiku-4-5-20251001", alias="ANTHROPIC_MODEL")
    anthropic_max_tokens: int = Field(default=1024, alias="ANTHROPIC_MAX_TOKENS")
    anthropic_temperature: float = Field(default=0.0, alias="ANTHROPIC_TEMPERATURE")
    validator_batch_size: int = Field(default=20, alias="VALIDATOR_BATCH_SIZE")

    # Collect request defaults
    default_threshold: float = Field(default=0.6, alias="DEFAULT_THRESHOLD")
    default_chunk_size: int = Field(default=2000, alias="DEFAULT_CHUNK_SIZE")
    default_max_total_comments: int = Field(default=500, alias="DEFAULT_MAX_TOTAL_COMMENTS")
    default_top_k: int = Field(default=10, alias="DEFAULT_TOP_K")



def get_settings() -> Settings:
    # У production можна кешувати (lru_cache), але для тестів простіше без кешу.
    return Settings()
