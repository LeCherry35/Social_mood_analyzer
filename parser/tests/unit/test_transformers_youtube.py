"""Phase 1.2 — Transformers YouTube."""

from external_api_connector.clients.youtube.transformers import (
    comment_to_envelope, threads_to_envelopes,
)
from external_api_connector.models.youtube import YouTubeComment, YouTubeCommentThread


class TestCommentToEnvelope:

    def test_basic_mapping(self, yt_comment):
        env = comment_to_envelope(yt_comment, search_query="ukraine news")
        assert env.source == "youtube"
        assert env.link == "https://www.youtube.com/watch?v=vid_abc"
        assert env.content.text == "Great video!"
        assert env.content.author == "TestUser"
        assert env.content.like_count == 42
        assert env.is_reply is False
        assert env.reply_depth == 0

    def test_reply_flags(self, yt_reply):
        env = comment_to_envelope(yt_reply, search_query="q", is_reply=True, reply_depth=1)
        assert env.is_reply is True
        assert env.reply_depth == 1
        assert env.metadata.parent_comment_id == "cmt_001"

    def test_metadata_mapping(self, yt_comment):
        env = comment_to_envelope(yt_comment, search_query="q")
        assert env.metadata.author_display_name == "TestUser"
        assert env.metadata.author_channel_id == "UC123"
        assert env.metadata.video_id == "vid_abc"
        assert env.metadata.platform_comment_id == "cmt_001"


class TestThreadsToEnvelopes:

    def test_single_thread_with_reply(self, yt_thread):
        envelopes = threads_to_envelopes([yt_thread], search_query="q")
        assert len(envelopes) == 2
        assert envelopes[0].is_reply is False
        assert envelopes[0].content.text == "Great video!"
        assert envelopes[1].is_reply is True
        assert envelopes[1].content.text == "Thanks!"

    def test_multiple_threads(self, yt_comment):
        t1 = YouTubeCommentThread(thread_id="t1", top_comment=yt_comment, replies=[])
        t2 = YouTubeCommentThread(
            thread_id="t2",
            top_comment=YouTubeComment(comment_id="c2", text="Top 2", video_id="vid_abc"),
            replies=[
                YouTubeComment(comment_id="r1", text="R1", video_id="vid_abc", parent_id="c2"),
                YouTubeComment(comment_id="r2", text="R2", video_id="vid_abc", parent_id="c2"),
            ],
        )
        envelopes = threads_to_envelopes([t1, t2], search_query="q")
        assert len(envelopes) == 4  # 1 + (1+2)

    def test_empty_threads(self):
        assert threads_to_envelopes([], search_query="q") == []

    def test_order_top_then_replies(self, yt_thread):
        envs = threads_to_envelopes([yt_thread], search_query="q")
        assert envs[0].reply_depth == 0
        assert envs[1].reply_depth == 1
