import pytest
from types import SimpleNamespace

from collector_service.core.config import Settings
from collector_service.clients.anthropic import AnthropicValidatorClient
from collector_service.models.domain import CandidateItem
from datetime import datetime, timezone


def _make_tool_response(scores: list[dict]) -> SimpleNamespace:
    """Build a fake Anthropic response with a tool_use content block."""
    return SimpleNamespace(
        content=[
            SimpleNamespace(
                type="tool_use",
                name="submit_scores",
                input={"scores": scores},
            )
        ]
    )


@pytest.mark.asyncio
async def test_validate_batch_structured_output(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    s = Settings()

    c1 = CandidateItem(source="youtube", item_id="v1", url="u1", title="t1", published_at=datetime.now(timezone.utc))
    c2 = CandidateItem(source="youtube", item_id="v2", url="u2", title="t2", published_at=datetime.now(timezone.utc))

    client = AnthropicValidatorClient(settings=s)

    class FakeMsg:
        @staticmethod
        async def create(**kwargs):
            assert "tools" in kwargs, "should pass tools for structured output"
            assert kwargs["tool_choice"]["type"] == "tool"
            return _make_tool_response([
                {"item_id": "v1", "score": 0.9},
                {"item_id": "v2", "score": 0.1},
            ])

    client._client.messages = FakeMsg()

    scored = await client.validate_batch(query="q", items=[c1, c2])
    assert len(scored) == 2
    assert {s.candidate.item_id for s in scored} == {"v1", "v2"}
    assert scored[0].score == 0.9
    assert scored[1].score == 0.1


@pytest.mark.asyncio
async def test_validate_batch_clamps_score(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    s = Settings()

    c1 = CandidateItem(source="youtube", item_id="v1", url="u1", title="t1", published_at=datetime.now(timezone.utc))

    client = AnthropicValidatorClient(settings=s)

    class FakeMsg:
        @staticmethod
        async def create(**kwargs):
            return _make_tool_response([{"item_id": "v1", "score": 1.5}])

    client._client.messages = FakeMsg()

    scored = await client.validate_batch(query="q", items=[c1])
    assert scored[0].score == 1.0


@pytest.mark.asyncio
async def test_validate_batch_skips_unknown_ids(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    s = Settings()

    c1 = CandidateItem(source="youtube", item_id="v1", url="u1", title="t1", published_at=datetime.now(timezone.utc))

    client = AnthropicValidatorClient(settings=s)

    class FakeMsg:
        @staticmethod
        async def create(**kwargs):
            return _make_tool_response([
                {"item_id": "v1", "score": 0.8},
                {"item_id": "unknown", "score": 0.5},
            ])

    client._client.messages = FakeMsg()

    scored = await client.validate_batch(query="q", items=[c1])
    assert len(scored) == 1
    assert scored[0].candidate.item_id == "v1"
