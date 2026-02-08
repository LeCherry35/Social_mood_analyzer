import pytest
import respx
import httpx
from datetime import datetime, timezone

from collector_service.core.config import Settings
from collector_service.clients.youtube import YouTubeClient


@pytest.mark.asyncio
@respx.mock
async def test_search_videos_returns_candidates(monkeypatch):
    monkeypatch.setenv("YOUTUBE_API_KEY", "k")
    monkeypatch.setenv("YOUTUBE_BASE_URL", "https://www.googleapis.com/youtube/v3")

    s = Settings()
    yt = YouTubeClient(settings=s)

    route = respx.get("https://www.googleapis.com/youtube/v3/search").mock(
        return_value=httpx.Response(
            200,
            json={
                "items": [
                    {
                        "id": {"videoId": "v1"},
                        "snippet": {"title": "t1", "publishedAt": "2026-02-01T10:00:00Z"},
                    }
                ]
            },
        )
    )

    out = await yt.search_videos(query="q", date_from="2026-01-25", date_to="2026-02-01", top_k=10)
    assert len(out) == 1
    assert out[0].item_id == "v1"
    assert "youtube.com/watch?v=v1" in out[0].url
    assert route.called

    await yt.aclose()


@pytest.mark.asyncio
@respx.mock
async def test_fetch_threads_paginates(monkeypatch):
    monkeypatch.setenv("YOUTUBE_API_KEY", "k")
    monkeypatch.setenv("YOUTUBE_BASE_URL", "https://www.googleapis.com/youtube/v3")

    s = Settings()
    yt = YouTubeClient(settings=s)

    # page1 -> has nextPageToken
    respx.get("https://www.googleapis.com/youtube/v3/commentThreads").mock(
        side_effect=[
            httpx.Response(
                200,
                json={
                    "items": [
                        {
                            "id": "t1",
                            "snippet": {
                                "totalReplyCount": 2,
                                "topLevelComment": {
                                    "id": "c1",
                                    "snippet": {
                                        "textDisplay": "hello",
                                        "authorDisplayName": "A",
                                        "publishedAt": "2026-02-01T10:00:00Z",
                                        "likeCount": 3,
                                    },
                                },
                            },
                        }
                    ],
                    "nextPageToken": "N",
                },
            ),
            # page2 -> no nextPageToken
            httpx.Response(
                200,
                json={
                    "items": [
                        {
                            "id": "t2",
                            "snippet": {
                                "totalReplyCount": 0,
                                "topLevelComment": {
                                    "id": "c2",
                                    "snippet": {
                                        "textDisplay": "world",
                                        "authorDisplayName": "B",
                                        "publishedAt": "2026-02-01T11:00:00Z",
                                        "likeCount": 0,
                                    },
                                },
                            },
                        }
                    ]
                },
            ),
        ]
    )

    out = await yt.fetch_threads(video_id="v1", max_comments=10)
    assert len(out) == 2
    assert out[0].comment_id in ("c1", "t1")  # залежить від того, де api поверне id
    assert out[0].replies == 2

    await yt.aclose()
