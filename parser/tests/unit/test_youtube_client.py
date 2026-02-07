"""Phase 1.7 — YouTubeClient з мокованим HTTP (respx)."""

import pytest
import respx
from httpx import Response

from external_api_connector.clients.youtube.client import YouTubeClient
from external_api_connector.core.exceptions import (
    APIClientError, APIQuotaExceededError, APINotFoundError,
)

YT_BASE = "https://www.googleapis.com/youtube/v3"


@pytest.fixture
def yt_client():
    return YouTubeClient(api_key="fake-key", timeout=5.0)


class TestSearchVideos:

    @respx.mock
    @pytest.mark.asyncio
    async def test_happy_path(self, yt_client):
        respx.get(f"{YT_BASE}/search").mock(return_value=Response(200, json={
            "items": [{
                "id": {"videoId": "v1"},
                "snippet": {
                    "title": "Test", "description": "d",
                    "publishedAt": "2026-01-01T00:00:00Z",
                    "channelTitle": "Ch", "channelId": "UC1",
                    "thumbnails": {},
                },
            }]
        }))
        videos = await yt_client.search_videos(query="test", max_results=1)
        assert len(videos) == 1
        assert videos[0].video_id == "v1"
        assert videos[0].title == "Test"

    @respx.mock
    @pytest.mark.asyncio
    async def test_empty_results(self, yt_client):
        respx.get(f"{YT_BASE}/search").mock(
            return_value=Response(200, json={"items": []})
        )
        assert await yt_client.search_videos(query="nothing") == []


class TestFetchThreads:

    def _thread_response(self, thread_id, text, next_token=None):
        resp = {
            "items": [{
                "id": thread_id,
                "snippet": {
                    "topLevelComment": {
                        "id": f"{thread_id}_c",
                        "snippet": {
                            "textOriginal": text, "authorDisplayName": "U",
                            "likeCount": 0, "publishedAt": "", "updatedAt": "",
                        },
                    },
                    "totalReplyCount": 0,
                },
            }],
        }
        if next_token:
            resp["nextPageToken"] = next_token
        return resp

    @respx.mock
    @pytest.mark.asyncio
    async def test_single_page(self, yt_client):
        respx.get(f"{YT_BASE}/commentThreads").mock(
            return_value=Response(200, json=self._thread_response("t1", "Hello"))
        )
        threads = await yt_client.fetch_all_comment_threads(
            video_id="v1", max_threads=10, fetch_all_replies=False,
        )
        assert len(threads) == 1
        assert threads[0].top_comment.text == "Hello"

    @respx.mock
    @pytest.mark.asyncio
    async def test_pagination(self, yt_client):
        route = respx.get(f"{YT_BASE}/commentThreads")
        route.side_effect = [
            Response(200, json=self._thread_response("t1", "P1", "tok2")),
            Response(200, json=self._thread_response("t2", "P2")),
        ]
        threads = await yt_client.fetch_all_comment_threads(
            video_id="v1", max_threads=100, fetch_all_replies=False,
        )
        assert len(threads) == 2

    @respx.mock
    @pytest.mark.asyncio
    async def test_fetch_all_replies_triggered(self, yt_client):
        """Якщо inline < totalReplyCount → comments.list запит."""
        respx.get(f"{YT_BASE}/commentThreads").mock(return_value=Response(200, json={
            "items": [{
                "id": "t1",
                "snippet": {
                    "topLevelComment": {
                        "id": "c1",
                        "snippet": {
                            "textOriginal": "top", "authorDisplayName": "U",
                            "likeCount": 0, "publishedAt": "", "updatedAt": "",
                        },
                    },
                    "totalReplyCount": 3,
                },
                "replies": {
                    "comments": [{
                        "id": "r1",
                        "snippet": {
                            "textOriginal": "inline reply", "authorDisplayName": "R",
                            "likeCount": 0, "publishedAt": "", "updatedAt": "",
                        },
                    }],
                },
            }],
        }))

        # comments.list returns the remaining replies
        respx.get(f"{YT_BASE}/comments").mock(return_value=Response(200, json={
            "items": [
                {"id": "r_full_1", "snippet": {
                    "textOriginal": "full reply 1", "authorDisplayName": "R",
                    "likeCount": 0, "publishedAt": "", "updatedAt": "",
                }},
                {"id": "r_full_2", "snippet": {
                    "textOriginal": "full reply 2", "authorDisplayName": "R",
                    "likeCount": 0, "publishedAt": "", "updatedAt": "",
                }},
                {"id": "r_full_3", "snippet": {
                    "textOriginal": "full reply 3", "authorDisplayName": "R",
                    "likeCount": 0, "publishedAt": "", "updatedAt": "",
                }},
            ],
        }))

        threads = await yt_client.fetch_all_comment_threads(
            video_id="v1", fetch_all_replies=True,
        )
        assert len(threads) == 1
        # After fetch_all_replies, inline replies replaced with full list
        assert len(threads[0].replies) == 3
        assert threads[0].has_more_replies is False


class TestErrorHandling:

    @respx.mock
    @pytest.mark.asyncio
    async def test_quota_exceeded(self, yt_client):
        respx.get(f"{YT_BASE}/search").mock(return_value=Response(403, json={
            "error": {"errors": [{"reason": "quotaExceeded"}], "code": 403}
        }))
        with pytest.raises(APIQuotaExceededError):
            await yt_client.search_videos(query="test")

    @respx.mock
    @pytest.mark.asyncio
    async def test_comments_disabled(self, yt_client):
        respx.get(f"{YT_BASE}/commentThreads").mock(return_value=Response(403, json={
            "error": {"errors": [{"reason": "commentsDisabled"}], "code": 403}
        }))
        threads = await yt_client.fetch_all_comment_threads(
            video_id="disabled", fetch_all_replies=False,
        )
        assert threads == []

    @respx.mock
    @pytest.mark.asyncio
    async def test_404(self, yt_client):
        respx.get(f"{YT_BASE}/search").mock(return_value=Response(404, json={}))
        with pytest.raises(APINotFoundError):
            await yt_client.search_videos(query="test")


class TestBaseClient:

    def test_empty_api_key(self):
        with pytest.raises(APIClientError, match="API key is required"):
            YouTubeClient(api_key="", timeout=5.0)
