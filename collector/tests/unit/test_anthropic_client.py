import pytest
from types import SimpleNamespace

from collector_service.core.config import Settings
from collector_service.clients.anthropic import AnthropicValidatorClient
from collector_service.models.domain import CandidateItem
from datetime import datetime, timezone


@pytest.mark.asyncio
async def test_validate_batch_parses_json(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    s = Settings()

    c1 = CandidateItem(source="youtube", item_id="v1", url="u1", title="t1", published_at=datetime.now(timezone.utc))
    c2 = CandidateItem(source="youtube", item_id="v2", url="u2", title="t2", published_at=datetime.now(timezone.utc))

    client = AnthropicValidatorClient(settings=s)

    class FakeMsg:
        @staticmethod
        async def create(**kwargs):
            # emulate resp.content blocks
            return SimpleNamespace(content=[SimpleNamespace(text='[{"item_id":"v1","score":0.9},{"item_id":"v2","score":0.1}]')])

    # monkeypatch internal SDK client
    client._client.messages = FakeMsg()

    scored = await client.validate_batch(query="q", items=[c1, c2])
    assert len(scored) == 2
    assert scored[0].candidate.item_id in ("v1","v2")
    

@pytest.mark.asyncio
async def test_extract_json_from_fenced_or_preamble(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    s = Settings()
    client = AnthropicValidatorClient(settings=s)

    class FakeMsg:
        @staticmethod
        async def create(**kwargs):
            return SimpleNamespace(
                content=[SimpleNamespace(text="Sure! ```json\n[{\"item_id\":\"v1\",\"score\":0.9}]\n```")]
            )

    client._client.messages = FakeMsg()

    c1 = CandidateItem(source="youtube", item_id="v1", url="u1", title="t1", published_at=datetime.now(timezone.utc))
    scored = await client.validate_batch(query="q", items=[c1])
    assert scored and scored[0].score == 0.9

