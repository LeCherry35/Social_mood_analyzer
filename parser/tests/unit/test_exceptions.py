"""Phase 1.4 — Exceptions."""

from external_api_connector.core.exceptions import (
    AppError, APIClientError, APIQuotaExceededError, APINotFoundError,
    MessagingError, PublishError, ValidationError, TransformationError,
)


class TestHierarchy:

    def test_api_client_is_app(self):
        assert issubclass(APIClientError, AppError)

    def test_quota_is_api_client(self):
        assert issubclass(APIQuotaExceededError, APIClientError)

    def test_not_found_is_api_client(self):
        assert issubclass(APINotFoundError, APIClientError)

    def test_publish_is_messaging(self):
        assert issubclass(PublishError, MessagingError)
        assert issubclass(MessagingError, AppError)

    def test_validation_is_app(self):
        assert issubclass(ValidationError, AppError)

    def test_transformation_is_app(self):
        assert issubclass(TransformationError, AppError)


class TestAPIClientErrorAttrs:

    def test_full_attrs(self):
        exc = APIClientError("err", status_code=403, response={"x": 1})
        assert exc.message == "err"
        assert exc.status_code == 403
        assert exc.response == {"x": 1}
        assert str(exc) == "err"

    def test_defaults(self):
        exc = APIClientError("simple")
        assert exc.status_code is None
        assert exc.response is None
        assert exc.details == {}
