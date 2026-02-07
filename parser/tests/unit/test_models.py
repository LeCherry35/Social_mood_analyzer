"""Phase 1.1 — Unit tests для Pydantic моделей."""

import uuid
import pytest
from pydantic import ValidationError

from external_api_connector.models.rabbitmq import (
    MessageEnvelope, CommentContent, CollectionResult,
)
from external_api_connector.models.facebook import FacebookAuthor


class TestMessageEnvelope:

    def test_defaults_auto_generated(self):
        env = MessageEnvelope(
            source="youtube", link="https://youtube.com/watch?v=x",
            content=CommentContent(text="hello"),
        )
        uuid.UUID(env.message_id, version=4)
        assert env.schema_version == "1.0.0"
        assert env.collected_at
        assert env.is_reply is False
        assert env.reply_depth == 0

    def test_unique_message_ids(self):
        def mk():
            return MessageEnvelope(
                source="youtube", link="http://x", content=CommentContent(text="t"),
            )
        assert mk().message_id != mk().message_id

    def test_serialization_roundtrip(self, sample_envelope):
        restored = MessageEnvelope.model_validate_json(sample_envelope.model_dump_json())
        assert restored.message_id == sample_envelope.message_id
        assert restored.content.text == sample_envelope.content.text

    def test_source_validation_rejects_twitter(self):
        with pytest.raises(ValidationError, match="source"):
            MessageEnvelope(
                source="twitter", link="http://x", content=CommentContent(text="t"),
            )

    @pytest.mark.parametrize("src", ["youtube", "facebook", "instagram", "tiktok"])
    def test_source_accepts_valid(self, src):
        env = MessageEnvelope(source=src, link="http://x", content=CommentContent(text="t"))
        assert env.source == src

    def test_reply_depth_negative_rejected(self):
        with pytest.raises(ValidationError, match="reply_depth"):
            MessageEnvelope(
                source="youtube", link="http://x",
                content=CommentContent(text="t"), reply_depth=-1,
            )


class TestCommentContent:

    def test_text_is_required(self):
        with pytest.raises(ValidationError, match="text"):
            CommentContent()

    def test_defaults(self):
        c = CommentContent(text="hello")
        assert c.author == "Unknown"
        assert c.like_count == 0

    def test_negative_likes_rejected(self):
        with pytest.raises(ValidationError, match="like_count"):
            CommentContent(text="t", like_count=-1)


class TestCollectionResult:

    def test_empty_defaults(self):
        r = CollectionResult(query="q", source="youtube")
        assert r.items_analyzed == 0
        assert r.total_comments == 0
        assert r.messages == []
        assert r.errors == []
        assert r.collected_at


class TestYouTubeModels:

    def test_video_item(self, yt_video):
        assert yt_video.video_id == "vid_abc"
        assert yt_video.title == "Test Video Title"

    def test_comment(self, yt_comment):
        assert yt_comment.comment_id == "cmt_001"
        assert yt_comment.parent_id == ""

    def test_thread(self, yt_thread):
        assert yt_thread.total_reply_count == 1
        assert len(yt_thread.replies) == 1
        assert yt_thread.has_more_replies is False


class TestFacebookModels:

    def test_post(self, fb_post):
        assert fb_post.post_id == "fb_post_001"
        assert fb_post.author.name == "PostAuthor"

    def test_comment(self, fb_comment):
        assert fb_comment.comment_id == "fb_cmt_001"
        assert fb_comment.parent_id == ""

    def test_author_defaults(self):
        a = FacebookAuthor()
        assert a.id == ""
        assert a.name == "Unknown"
