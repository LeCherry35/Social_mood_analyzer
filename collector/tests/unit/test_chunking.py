import json
from datetime import datetime, timezone
from collector_service.models.domain import CommentItem
from collector_service.models.messaging import ChunkMessage
from collector_service.pipeline.chunking import chunk_comments, ItemInfo


_ITEMS_INFO = {
    "v1": ItemInfo(link="https://www.youtube.com/watch?v=v1", channel_id="UC1", video_id="v1"),
    "v2": ItemInfo(link="https://www.youtube.com/watch?v=v2", channel_id="UC2", video_id="v2"),
}


def _c(text: str, *, source="youtube", item_id="v1", comment_id="c1",
       parent_id=None, reactions=0, replies=0):
    return CommentItem(
        source=source,
        item_id=item_id,
        comment_id=comment_id,
        parent_id=parent_id,
        author="",
        text=text,
        created_at=datetime(2026, 2, 7, tzinfo=timezone.utc),
        reactions=reactions,
        replies=replies,
        author_hash="hash123",
        resonance=1.23,
    )


def test_chunking_empty():
    out = chunk_comments(
        comments=[], chunk_size=500, request="q",
        time_gap="2026-01-25..2026-02-01", items_info=_ITEMS_INFO,
    )
    assert out == []


def test_chunking_groups_by_item():
    comments = [
        _c("a" * 50, item_id="v1", comment_id="c1"),
        _c("b" * 50, item_id="v2", comment_id="c2"),
    ]
    out = chunk_comments(
        comments=comments, chunk_size=500, request="q",
        time_gap="2026-01-25..2026-02-01", items_info=_ITEMS_INFO,
    )
    assert len(out) == 2
    # кожен чанк має один коментар з metadata.item_id
    item_ids = {m.comments[0]["metadata"]["item_id"] for m in out}
    assert item_ids == {"v1", "v2"}


def test_chunking_respects_size_and_splits_huge_comment():
    huge = _c("x" * 5000, comment_id="huge")
    out = chunk_comments(
        comments=[huge], chunk_size=400, request="q",
        time_gap="2026-01-25..2026-02-01", items_info=_ITEMS_INFO,
    )
    assert len(out) > 1  # split happened
    assert all(len(m.comments) == 1 for m in out)

    # message body is valid json with new format
    body = out[0].to_amqp_body()
    data = json.loads(body.decode("utf-8"))
    assert data["request"] == "q"
    assert data["source"] == "youtube"
    assert data["time_gap"] == "2026-01-25..2026-02-01"

    comment = data["comments"][0]
    # metadata
    assert comment["metadata"]["item_id"] == "v1"
    assert comment["metadata"]["link"] == "https://www.youtube.com/watch?v=v1"
    assert comment["metadata"]["type"] == "comment"
    assert comment["metadata"]["comment_id"] == "huge"
    assert comment["metadata"]["parent_id"] is None
    # content
    assert comment["content"]["author"] == "hash123"
    assert comment["content"]["resonance"] == 1.23


def test_reply_has_type_reply():
    reply = _c("reply text", comment_id="r1", parent_id="c1")
    out = chunk_comments(
        comments=[reply], chunk_size=2000, request="q",
        time_gap="2026-01-25..2026-02-01", items_info=_ITEMS_INFO,
    )
    assert len(out) == 1
    comment = out[0].comments[0]
    assert comment["metadata"]["type"] == "reply"
    assert comment["metadata"]["parent_id"] == "c1"
