from datetime import datetime, timezone, timedelta
from collector_service.models.domain import CommentItem
from collector_service.pipeline.normalize import clean_text, normalize_comment


def test_clean_text_basic():
    assert clean_text("  hello   world ") == "hello world"
    assert clean_text("a\u00A0b") == "a b"  # NBSP
    assert clean_text("\u0000hi\u0007") == "hi"


def test_normalize_comment_utc_and_nonnegative():
    dt = datetime(2026, 2, 7, 12, 0, tzinfo=timezone(timedelta(hours=2)))
    c = CommentItem(
        source="youtube",
        item_id="v1",
        comment_id="c1",
        parent_id=None,
        author="  John  ",
        text="  test   ",
        created_at=dt,
        reactions=-5,
        replies=-1,
    )
    out = normalize_comment(c)
    assert out.created_at.tzinfo is not None
    assert out.created_at.utcoffset() == timedelta(0)
    assert out.text == "test"
    assert out.author == "John"
    assert out.reactions == 0
    assert out.replies == 0
