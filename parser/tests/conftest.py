"""
Shared fixtures для всіх тестів parser.
"""

import pytest

from external_api_connector.models.rabbitmq import (
    MessageEnvelope,
    CommentContent,
    CollectionResult,
)
from external_api_connector.models.youtube import (
    YouTubeVideoItem,
    YouTubeComment,
    YouTubeCommentThread,
)
from external_api_connector.models.facebook import (
    FacebookPost,
    FacebookAuthor,
    FacebookComment,
)


# ================================================================
# YouTube fixtures
# ================================================================

@pytest.fixture
def yt_comment():
    return YouTubeComment(
        comment_id="cmt_001",
        text="Great video!",
        author_display_name="TestUser",
        author_channel_url="https://youtube.com/channel/UC123",
        author_channel_id="UC123",
        like_count=42,
        published_at="2026-01-15T10:00:00Z",
        updated_at="2026-01-15T10:00:00Z",
        parent_id="",
        video_id="vid_abc",
    )


@pytest.fixture
def yt_reply():
    return YouTubeComment(
        comment_id="cmt_002",
        text="Thanks!",
        author_display_name="ReplyUser",
        author_channel_url="",
        author_channel_id="UC456",
        like_count=5,
        published_at="2026-01-15T11:00:00Z",
        updated_at="2026-01-15T11:00:00Z",
        parent_id="cmt_001",
        video_id="vid_abc",
    )


@pytest.fixture
def yt_thread(yt_comment, yt_reply):
    return YouTubeCommentThread(
        thread_id="thread_001",
        top_comment=yt_comment,
        total_reply_count=1,
        replies=[yt_reply],
        has_more_replies=False,
    )


@pytest.fixture
def yt_video():
    return YouTubeVideoItem(
        video_id="vid_abc",
        title="Test Video Title",
        description="Test description",
        published_at="2026-01-01T00:00:00Z",
        channel_title="TestChannel",
        channel_id="UCtest",
    )


# ================================================================
# Facebook fixtures
# ================================================================

@pytest.fixture
def fb_comment():
    return FacebookComment(
        comment_id="fb_cmt_001",
        text="Nice post!",
        author_display_name="FBUser",
        author_id="fb_user_001",
        like_count=10,
        reply_count=0,
        published_at="2026-02-01T12:00:00Z",
        parent_id="",
        post_id="fb_post_001",
    )


@pytest.fixture
def fb_reply_comment():
    return FacebookComment(
        comment_id="fb_cmt_002",
        text="I agree!",
        author_display_name="FBReplyUser",
        author_id="fb_user_002",
        like_count=3,
        reply_count=0,
        published_at="2026-02-01T13:00:00Z",
        parent_id="fb_cmt_001",
        post_id="fb_post_001",
    )


@pytest.fixture
def fb_post():
    return FacebookPost(
        post_id="fb_post_001",
        text="Hello world",
        author=FacebookAuthor(id="author_001", name="PostAuthor"),
        published_at="2026-02-01T10:00:00Z",
        url="https://facebook.com/post/fb_post_001",
        comments_count=5,
    )


# ================================================================
# Envelope fixtures
# ================================================================

@pytest.fixture
def sample_envelope():
    return MessageEnvelope(
        source="youtube",
        link="https://www.youtube.com/watch?v=vid_abc",
        published_at="2026-01-15T10:00:00Z",
        search_query="test query",
        content=CommentContent(text="Great video!", author="TestUser", like_count=42),
    )


@pytest.fixture
def sample_collection_result(sample_envelope):
    return CollectionResult(
        query="test query",
        source="youtube",
        items_analyzed=1,
        total_comments=1,
        messages=[sample_envelope],
    )
