"""Phase 1.2 — Transformers Facebook."""

from external_api_connector.clients.facebook.transformers import (
    fb_comment_to_envelope, fb_comments_to_envelopes,
)


class TestFbCommentToEnvelope:

    def test_basic_mapping(self, fb_comment):
        env = fb_comment_to_envelope(
            fb_comment, search_query="q", post_url="https://facebook.com/post/123",
        )
        assert env.source == "facebook"
        assert env.link == "https://facebook.com/post/123"
        assert env.content.text == "Nice post!"
        assert env.content.author == "FBUser"
        assert env.is_reply is False

    def test_post_url_fallback(self, fb_comment):
        env = fb_comment_to_envelope(fb_comment, search_query="q", post_url="")
        assert env.link == "https://www.facebook.com/fb_post_001"

    def test_metadata_extra(self, fb_comment):
        env = fb_comment_to_envelope(fb_comment, search_query="q")
        assert env.metadata.extra["post_id"] == "fb_post_001"
        assert env.metadata.author_channel_id == "fb_user_001"


class TestFbCommentsToEnvelopes:

    def test_reply_detection(self, fb_comment, fb_reply_comment):
        envs = fb_comments_to_envelopes([fb_comment, fb_reply_comment], search_query="q")
        assert len(envs) == 2
        assert envs[0].is_reply is False
        assert envs[0].reply_depth == 0
        assert envs[1].is_reply is True
        assert envs[1].reply_depth == 1

    def test_empty_list(self):
        assert fb_comments_to_envelopes([], search_query="q") == []
