"""
Phase 5.1 — Worker unit tests для models.py.

Worker має standalone копію MessageEnvelope (не залежить від parser).
Тестуємо:
    - to_mongo_document(): ingested_at, збереження полів
    - validate_schema(): supported/unsupported versions, empty fields
    - Pydantic validation: required fields, defaults
"""

import uuid
from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

# Worker models — standalone, імпортуємо напряму
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from models import MessageEnvelope, CommentContent, CommentMetadata, SUPPORTED_SCHEMA_VERSIONS


# ================================================================
# Fixtures
# ================================================================

def _make_envelope(**overrides):
    """Фабрика валідного envelope для тестів."""
    defaults = dict(
        message_id=str(uuid.uuid4()),
        schema_version="1.0.0",
        source="youtube",
        link="https://www.youtube.com/watch?v=test",
        published_at="2026-01-15T10:00:00Z",
        collected_at="2026-01-15T10:05:00Z",
        search_query="test query",
        content=CommentContent(text="Test comment", author="User", like_count=5),
        metadata=CommentMetadata(
            author_display_name="User",
            video_id="test",
            platform_comment_id="cmt_001",
        ),
        is_reply=False,
        reply_depth=0,
    )
    defaults.update(overrides)
    return MessageEnvelope(**defaults)


# ================================================================
# to_mongo_document()
# ================================================================

class TestToMongoDocument:

    def test_adds_ingested_at(self):
        env = _make_envelope()
        doc = env.to_mongo_document()

        assert "ingested_at" in doc
        # ingested_at повинен бути валідною ISO датою із Z
        assert doc["ingested_at"].endswith("Z")
        # Парсимо щоб перевірити формат
        dt = datetime.fromisoformat(doc["ingested_at"].replace("Z", "+00:00"))
        assert dt.tzinfo is not None

    def test_preserves_all_fields(self):
        env = _make_envelope(
            message_id="fixed-id-123",
            source="facebook",
            link="https://facebook.com/post/123",
            search_query="ukraine",
            is_reply=True,
            reply_depth=1,
        )
        doc = env.to_mongo_document()

        assert doc["message_id"] == "fixed-id-123"
        assert doc["source"] == "facebook"
        assert doc["link"] == "https://facebook.com/post/123"
        assert doc["search_query"] == "ukraine"
        assert doc["is_reply"] is True
        assert doc["reply_depth"] == 1
        assert doc["schema_version"] == "1.0.0"

    def test_content_serialized(self):
        env = _make_envelope(
            content=CommentContent(text="Hello world", author="Alice", like_count=42),
        )
        doc = env.to_mongo_document()

        assert doc["content"]["text"] == "Hello world"
        assert doc["content"]["author"] == "Alice"
        assert doc["content"]["like_count"] == 42

    def test_metadata_serialized(self):
        env = _make_envelope(
            metadata=CommentMetadata(
                author_display_name="Bob",
                video_id="vid_xyz",
                platform_comment_id="plat_001",
                parent_comment_id="plat_000",
                extra={"custom_key": "custom_val"},
            ),
        )
        doc = env.to_mongo_document()

        assert doc["metadata"]["author_display_name"] == "Bob"
        assert doc["metadata"]["video_id"] == "vid_xyz"
        assert doc["metadata"]["platform_comment_id"] == "plat_001"
        assert doc["metadata"]["parent_comment_id"] == "plat_000"
        assert doc["metadata"]["extra"] == {"custom_key": "custom_val"}

    def test_no_mongo_id_field(self):
        """to_mongo_document НЕ додає _id — MongoDB генерує ObjectId."""
        doc = _make_envelope().to_mongo_document()
        assert "_id" not in doc

    def test_ingested_at_is_recent(self):
        """ingested_at має бути ~зараз (не published_at чи collected_at)."""
        before = datetime.now(timezone.utc)
        doc = _make_envelope().to_mongo_document()
        after = datetime.now(timezone.utc)

        ingested = datetime.fromisoformat(doc["ingested_at"].replace("Z", "+00:00"))
        assert before <= ingested <= after


# ================================================================
# validate_schema()
# ================================================================

class TestValidateSchema:

    def test_valid_envelope(self):
        env = _make_envelope()
        assert env.validate_schema() is None

    def test_unsupported_schema_version(self):
        env = _make_envelope(schema_version="2.0.0")
        error = env.validate_schema()
        assert error is not None
        assert "2.0.0" in error
        assert "Unsupported" in error

    def test_empty_message_id(self):
        env = _make_envelope(message_id="")
        error = env.validate_schema()
        assert error is not None
        assert "message_id" in error

    def test_empty_source(self):
        env = _make_envelope(source="")
        error = env.validate_schema()
        assert error is not None
        assert "source" in error

    def test_empty_content_text(self):
        env = _make_envelope(content=CommentContent(text="", author="A"))
        error = env.validate_schema()
        assert error is not None
        assert "content.text" in error

    def test_supported_versions_set(self):
        """Перевірка що SUPPORTED_SCHEMA_VERSIONS містить поточну."""
        assert "1.0.0" in SUPPORTED_SCHEMA_VERSIONS

    @pytest.mark.parametrize("bad_version", ["0.9.0", "1.1.0", "2.0.0", ""])
    def test_rejected_versions(self, bad_version):
        env = _make_envelope(schema_version=bad_version or "0.0.0")
        # Підміна після створення, бо пустий string може бути валідний для Pydantic
        env.schema_version = bad_version if bad_version else "0.0.0"
        assert env.validate_schema() is not None


# ================================================================
# Pydantic Validation
# ================================================================

class TestPydanticValidation:

    def test_message_id_required(self):
        """message_id — required field у worker (на відміну від parser де default_factory)."""
        with pytest.raises(ValidationError, match="message_id"):
            MessageEnvelope(source="youtube")

    def test_source_required(self):
        with pytest.raises(ValidationError, match="source"):
            MessageEnvelope(message_id="id-1")

    def test_defaults(self):
        env = MessageEnvelope(message_id="id-1", source="youtube")
        assert env.schema_version == "1.0.0"
        assert env.is_reply is False
        assert env.reply_depth == 0
        assert env.content.text == ""
        assert env.content.author == "Unknown"
        assert env.metadata.author_display_name == "Unknown"

    def test_from_json_roundtrip(self):
        """Симуляція parser → RabbitMQ → worker десеріалізації."""
        env = _make_envelope()
        json_str = env.model_dump_json()

        # Worker десеріалізує із JSON (як у _process_message)
        raw = __import__("json").loads(json_str)
        restored = MessageEnvelope(**raw)

        assert restored.message_id == env.message_id
        assert restored.source == env.source
        assert restored.content.text == env.content.text
        assert restored.metadata.video_id == env.metadata.video_id

    def test_extra_fields_ignored(self):
        """Worker не падає якщо parser додав нове поле (forward compatibility)."""
        raw = {
            "message_id": "id-1",
            "source": "youtube",
            "content": {"text": "hello"},
            "new_future_field": "should be ignored",
        }
        # Pydantic v2 за замовчуванням ігнорує extra (якщо model_config не забороняє)
        env = MessageEnvelope(**raw)
        assert env.message_id == "id-1"
