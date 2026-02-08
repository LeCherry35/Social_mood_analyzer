# uv run python -m pytest tests/unit -v
from collector_service.core.config import Settings


def test_settings_defaults_and_env(set_test_env):
    s = Settings()
    assert s.app_env == "test"
    assert s.rabbitmq_exchange == "comments.exchange"
    assert s.rabbitmq_queue == "comments.chunks.q"
    assert s.max_pages == 5
    assert s.retry_max_attempts == 3
