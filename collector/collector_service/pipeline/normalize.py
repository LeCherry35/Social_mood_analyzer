from __future__ import annotations

import re
import unicodedata
from datetime import datetime
from typing import Iterable

from collector_service.models.domain import CommentItem, ensure_utc


_ws_re = re.compile(r"\s+")
_nulls_re = re.compile(r"[\u0000-\u001F\u007F]")  # control chars


def clean_text(text: str) -> str:
    t = text or ""
    t = unicodedata.normalize("NFKC", t)
    t = _nulls_re.sub(" ", t)
    t = t.replace("\u00A0", " ")  # NBSP
    t = _ws_re.sub(" ", t).strip()
    return t


def normalize_comment(c: CommentItem) -> CommentItem:
    # UTC + clean text
    dt_utc = ensure_utc(c.created_at)
    cleaned = clean_text(c.text)
    author_clean = clean_text(c.author)
    # reactions/replies: не даємо піти в мінус
    reactions = max(0, int(c.reactions))
    replies = max(0, int(c.replies))
    return c.with_updates(
        text=cleaned,
        author=author_clean,
        created_at=dt_utc,
        reactions=reactions,
        replies=replies,
    )


def normalize_comments(comments: Iterable[CommentItem]) -> list[CommentItem]:
    return [normalize_comment(c) for c in comments]
