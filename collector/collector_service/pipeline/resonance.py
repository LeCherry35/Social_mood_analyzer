from __future__ import annotations

import math
from typing import Iterable

from collector_service.models.domain import CommentItem


def compute_resonance(reactions: int, replies: int) -> float:
    r = max(0, int(reactions))
    rep = max(0, int(replies))
    return math.log1p(r) + 0.5 * math.log1p(rep)


def with_resonance(c: CommentItem) -> CommentItem:
    score = compute_resonance(c.reactions, c.replies)
    return c.with_updates(resonance=score)


def add_resonance(comments: Iterable[CommentItem]) -> list[CommentItem]:
    return [with_resonance(c) for c in comments]
