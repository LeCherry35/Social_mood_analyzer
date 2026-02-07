"""Phase 1.6 — Config."""

import pytest
from pydantic import ValidationError
from external_api_connector.core.config import Settings


class TestSettings:

    def test_from_env(self, monkeypatch):
        monkeypatch.setenv("YOUTUBE_API_KEY", "test-key")
        monkeypatch.setenv("RAPIDAPI_KEY", "rapid-key")
        monkeypatch.setenv("HTTP_TIMEOUT", "30.0")
        monkeypatch.setenv("ENVIRONMENT", "production")
        s = Settings()
        assert s.youtube_api_key == "test-key"
        assert s.rapidapi_key == "rapid-key"
        assert s.http_timeout == 30.0
        assert s.environment == "production"

    def test_defaults(self, monkeypatch):
        monkeypatch.setenv("YOUTUBE_API_KEY", "k")
        s = Settings()
        assert s.environment == "development"
        assert s.log_level == "info"
        assert s.app_port == 8000
        assert s.http_timeout == 15.0

    def test_timeout_too_low(self, monkeypatch):
        monkeypatch.setenv("YOUTUBE_API_KEY", "k")
        monkeypatch.setenv("HTTP_TIMEOUT", "0.5")
        with pytest.raises(ValidationError, match="http_timeout"):
            Settings()

    def test_timeout_too_high(self, monkeypatch):
        monkeypatch.setenv("YOUTUBE_API_KEY", "k")
        monkeypatch.setenv("HTTP_TIMEOUT", "999")
        with pytest.raises(ValidationError, match="http_timeout"):
            Settings()

    def test_invalid_log_level(self, monkeypatch):
        monkeypatch.setenv("YOUTUBE_API_KEY", "k")
        monkeypatch.setenv("LOG_LEVEL", "verbose")
        with pytest.raises(ValidationError, match="log_level"):
            Settings()
