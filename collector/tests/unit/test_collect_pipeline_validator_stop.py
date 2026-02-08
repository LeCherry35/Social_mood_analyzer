import pytest
from datetime import datetime, timezone

from collector_service.core.config import Settings
from collector_service.core.exceptions import ValidationServiceError
from collector_service.models.api import CollectRequest
from collector_service.models.domain import CandidateItem, ScoredItem, CommentItem
from collector_service.collect_pipeline import run_collect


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
        return [CommentItem(
            source="youtube", item_id=video_id, comment_id="c1", parent_id=None,
            author="A", text="hi", created_at=datetime(2026,2,1,tzinfo=timezone.utc),
            reactions=0, replies=0
        )]
    async def fetch_replies(self, *, parent_comment_id, video_id, max_replies):
        return []

    async def enrich_candidates(self, candidates):
        return candidates


class FakePublisher:
    def __init__(self): self.sent = []
    async def publish(self, body: bytes, routing_key=None): self.sent.append(body)


class FailingValidator:
    async def validate_candidates(self, *, query, items, threshold):
        raise ValidationServiceError("Anthropic down")


@pytest.mark.asyncio
async def test_validator_failure_stops_before_publish(monkeypatch):
    monkeypatch.setenv("PII_SALT", "SALT")
    s = Settings()
    yt = FakeYouTube()
    pub = FakePublisher()
    val = FailingValidator()

    req = CollectRequest(query="q", sources=["youtube"], top_k=1, max_total_comments=10, chunk_size=500, threshold=0.6)

    with pytest.raises(ValidationServiceError):
        await run_collect(req=req, settings=s, youtube=yt, anthropic=val, publisher=pub)

    assert pub.sent == []  # CRITICAL: nothing published
