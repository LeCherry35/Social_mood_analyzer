"""
Ієрархія виключень для External API Connector.

Принцип: кожен шар має свій базовий Exception,
щоб можна було ловити помилки на рівні шару.
"""

from typing import Optional, Dict, Any


# ============================================================
# BASE
# ============================================================

class AppError(Exception):
    """Базова помилка додатку."""

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


# ============================================================
# API CLIENT LAYER
# ============================================================

class APIClientError(AppError):
    """Помилка при взаємодії з зовнішнім API."""

    def __init__(
        self,
        message: str,
        status_code: Optional[int] = None,
        response: Optional[Dict[str, Any]] = None,
        details: Optional[Dict[str, Any]] = None,
    ):
        self.status_code = status_code
        self.response = response
        super().__init__(message, details)


class APIQuotaExceededError(APIClientError):
    """Квота API вичерпана (YouTube: 403 з reason=quotaExceeded)."""
    pass


class APINotFoundError(APIClientError):
    """Ресурс не знайдено (404) або коментарі вимкнені (403 commentsDisabled)."""
    pass


# ============================================================
# MESSAGING LAYER
# ============================================================

class MessagingError(AppError):
    """Помилка RabbitMQ (публікація, з'єднання)."""
    pass


class PublishError(MessagingError):
    """Не вдалось опублікувати повідомлення."""
    pass


class ConnectionError(MessagingError):
    """Не вдалось з'єднатись із RabbitMQ."""
    pass


# ============================================================
# VALIDATION / TRANSFORMATION
# ============================================================

class ValidationError(AppError):
    """Помилка валідації даних (невірний формат, відсутнє поле)."""
    pass


class TransformationError(AppError):
    """Помилка трансформації даних між форматами."""
    pass
