import pytest
from datetime import datetime, timezone

from collector_service.core.config import Settings
from collector_service.collect_pipeline import run_collect
from collector_service.models.api import CollectRequest
from collector_service.models.domain import CandidateItem, ScoredItem, CommentItem


class FakeYouTube:
    async def search_videos(self, *, query, date_from, date_to, top_k):
        return [
            CandidateItem(
                source="youtube",
                item_id="v1",
                url="u",
                title="t",
                published_at=datetime(2026, 2, 1, tzinfo=timezone.utc),
            )
        ]

    async def fetch_threads(self, *, video_id, max_comments):
        return [
            CommentItem(
                source="youtube",
                item_id=video_id,
                comment_id="c1",
                parent_id=None,
                author="Alice",
                text="hello",
                created_at=datetime(2026, 2, 1, tzinfo=timezone.utc),
                reactions=2,
                replies=0,
            )
        ]

    async def fetch_replies(self, *, parent_comment_id, video_id, max_replies):
        return []

    async def enrich_candidates(self, candidates):
        return candidates


class FakePublisher:
    def __init__(self):
        self.sent = []

    async def publish(self, body: bytes, routing_key=None):
        self.sent.append(body)


class FakeValidator:
    def __init__(self):
        self.calls = 0

    async def validate_candidates(self, *, query, items, threshold):
        self.calls += 1
        # робимо всіх кандидатів релевантними з score=1.0
        return [ScoredItem(candidate=i, score=1.0) for i in items]


@pytest.mark.asyncio
async def test_collect_pipeline_happy_path(monkeypatch):
    monkeypatch.setenv("PII_SALT", "SALT")
    monkeypatch.setenv("YOUTUBE_API_KEY", "k")

    s = Settings()
    yt = FakeYouTube()
    pub = FakePublisher()
    val = FakeValidator()

    req = CollectRequest(
        query="q",
        sources=["youtube"],
        top_k=1,
        max_total_comments=10,
        chunk_size=500,
        threshold=0.6,
    )

    resp = await run_collect(req=req, settings=s, youtube=yt, anthropic=val, publisher=pub)

    assert resp.items_found == 1
    assert resp.items_relevant == 1
    assert resp.comments_extracted == 1
    assert resp.chunks_published >= 1
    assert len(pub.sent) == resp.chunks_published

    # Validator має бути викликаний
    assert val.calls == 1
