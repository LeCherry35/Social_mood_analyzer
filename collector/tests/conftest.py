import os
import pytest


@pytest.fixture
def set_test_env(monkeypatch):
    # У тестах краще явно задати базові env, щоб Settings не залежали від машини
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("LOG_LEVEL", "INFO")
    monkeypatch.setenv("RABBITMQ_URL", os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/"))
    monkeypatch.setenv("RABBITMQ_EXCHANGE", "comments.exchange")
    monkeypatch.setenv("RABBITMQ_QUEUE", "comments.chunks.q")
    monkeypatch.setenv("RABBITMQ_DLX", "comments.dlx")
    monkeypatch.setenv("RABBITMQ_DLQ", "comments.chunks.dlq")
    yield
