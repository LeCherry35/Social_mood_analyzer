class CollectorError(Exception):
    """Base error for collector service."""


class ExternalAPIError(CollectorError):
    """External dependency failed (timeouts, 5xx, etc.)."""


class ValidationServiceError(CollectorError):
    """Anthropic validation layer failed fully."""


class PublishError(CollectorError):
    """RabbitMQ publish failed."""
