import math
from datetime import datetime, timezone
from collector_service.models.domain import CommentItem
from collector_service.pipeline.resonance import compute_resonance, with_resonance


def test_compute_resonance_formula():
    r = compute_resonance(0, 0)
    assert r == 0.0

    r2 = compute_resonance(9, 3)
    assert abs(r2 - (math.log1p(9) + 0.5 * math.log1p(3))) < 1e-9

    # negative -> treated as 0
    r3 = compute_resonance(-10, -5)
    assert r3 == 0.0


def test_with_resonance_sets_field():
    c = CommentItem(
        source="youtube",
        item_id="v1",
        comment_id="c1",
        parent_id=None,
        author="",
        text="x",
        created_at=datetime(2026, 2, 7, tzinfo=timezone.utc),
        reactions=10,
        replies=4,
    )
    out = with_resonance(c)
    assert out.resonance is not None
    assert out.resonance > 0
