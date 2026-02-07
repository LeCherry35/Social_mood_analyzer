"""Phase 1.8 — Aggregator з мокованими клієнтами."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from external_api_connector.services.aggregator import Aggregator
from external_api_connector.core.exceptions import ValidationError, APIClientError
from external_api_connector.models.rabbitmq import CollectionResult, MessageEnvelope, CommentContent
from external_api_connector.models.youtube import YouTubeVideoItem, YouTubeCommentThread, YouTubeComment
from external_api_connector.models.facebook import FacebookPost, FacebookAuthor, FacebookComment


def _make_envelope(source="youtube", text="text"):
    return MessageEnvelope(
        source=source, link="http://x", content=CommentContent(text=text),
    )


# ================================================================
# YouTube
# ================================================================

class TestCollectYouTube:

    @pytest.mark.asyncio
    async def test_happy_path(self):
        yt_client = AsyncMock()
        yt_client.search_videos = AsyncMock(return_value=[
            YouTubeVideoItem(video_id="v1", title="T"),
        ])
        yt_client.fetch_all_comment_threads = AsyncMock(return_value=[
            YouTubeCommentThread(
                thread_id="t1",
                top_comment=YouTubeComment(
                    comment_id="c1", text="Hello", video_id="v1",
                ),
                replies=[],
            ),
        ])

        agg = Aggregator(youtube_client=yt_client)
        result = await agg.collect(source="youtube", query="test", top_k=1)

        assert isinstance(result, CollectionResult)
        assert result.source == "youtube"
        assert result.items_analyzed == 1
        assert result.total_comments == 1
        assert len(result.messages) == 1
        assert result.messages[0].content.text == "Hello"

    @pytest.mark.asyncio
    async def test_no_youtube_client(self):
        agg = Aggregator(youtube_client=None)
        with pytest.raises(ValidationError, match="YouTube client not configured"):
            await agg.collect(source="youtube", query="test")

    @pytest.mark.asyncio
    async def test_partial_failure(self):
        """3 відео, 1 fails → 2 analyzed, 1 error."""
        yt_client = AsyncMock()
        yt_client.search_videos = AsyncMock(return_value=[
            YouTubeVideoItem(video_id=f"v{i}", title=f"T{i}") for i in range(3)
        ])

        call_count = 0
        async def fetch_side_effect(video_id, **kwargs):
            nonlocal call_count
            call_count += 1
            if video_id == "v1":
                raise APIClientError("Comments disabled", status_code=403)
            return [YouTubeCommentThread(
                thread_id=f"t_{video_id}",
                top_comment=YouTubeComment(
                    comment_id=f"c_{video_id}", text=f"Comment {video_id}", video_id=video_id,
                ),
                replies=[],
            )]

        yt_client.fetch_all_comment_threads = AsyncMock(side_effect=fetch_side_effect)

        agg = Aggregator(youtube_client=yt_client)
        result = await agg.collect(source="youtube", query="test", top_k=3)

        assert result.items_analyzed == 2
        assert len(result.errors) == 1
        assert "v1" in result.errors[0]


# ================================================================
# Facebook
# ================================================================

class TestCollectFacebook:

    @pytest.mark.asyncio
    async def test_happy_path(self):
        fb_client = AsyncMock()
        fb_client.search_posts = AsyncMock(return_value=[
            FacebookPost(
                post_id="p1", text="Post", url="https://fb.com/p1",
                author=FacebookAuthor(id="a1", name="Author"),
            ),
        ])
        fb_client.get_post_comments = AsyncMock(return_value=[
            FacebookComment(
                comment_id="fc1", text="Comment!", author_display_name="U",
                post_id="p1",
            ),
        ])

        agg = Aggregator(facebook_client=fb_client)
        result = await agg.collect(source="facebook", query="test", top_k=1)

        assert result.source == "facebook"
        assert result.items_analyzed == 1
        assert result.total_comments == 1
        assert result.messages[0].source == "facebook"

    @pytest.mark.asyncio
    async def test_no_facebook_client(self):
        agg = Aggregator(facebook_client=None)
        with pytest.raises(ValidationError, match="Facebook client not configured"):
            await agg.collect(source="facebook", query="test")


# ================================================================
# Unified
# ================================================================

class TestAggregatorUnified:

    @pytest.mark.asyncio
    async def test_unsupported_source(self):
        agg = Aggregator()
        with pytest.raises(ValidationError, match="Unsupported source"):
            await agg.collect(source="twitter", query="test")

    def test_supported_sources(self):
        agg = Aggregator(
            youtube_client=MagicMock(),
            facebook_client=MagicMock(),
        )
        sources = agg.supported_sources
        assert "youtube" in sources
        assert "facebook" in sources

    def test_supported_sources_partial(self):
        agg = Aggregator(youtube_client=None, facebook_client=MagicMock())
        assert agg.supported_sources == ["facebook"]
