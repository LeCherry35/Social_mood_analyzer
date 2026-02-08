from datetime import datetime, timezone
from collector_service.models.domain import CommentItem
from collector_service.pipeline.anonymize import anonymize_comment


def test_anonymize_deterministic_hash_and_strip_pii():
    c = CommentItem(
        source="facebook",
        item_id="p1",
        comment_id="c1",
        parent_id=None,
        author="Alice",
        text="email: alice@example.com phone +380 50 123 45 67 https://site.com @alice",
        created_at=datetime(2026, 2, 7, 10, 0, tzinfo=timezone.utc),
        reactions=1,
        replies=0,
    )
    out1 = anonymize_comment(c, salt="SALT")
    out2 = anonymize_comment(c, salt="SALT")
    assert out1.author == ""
    assert out1.author_hash == out2.author_hash
    assert "[email]" in out1.text
    assert "[phone]" in out1.text
    assert "[link]" in out1.text
    assert "[handle]" in out1.text

    out3 = anonymize_comment(c, salt="DIFF")
    assert out3.author_hash != out1.author_hash
