from __future__ import annotations

import json
from dataclasses import dataclass
from typing import List
from uuid import uuid4

from collector_service.models.domain import CommentItem, ensure_utc


@dataclass(frozen=True)
class ChunkMessage:
    chunk_id: str
    source: str  # youtube/facebook
    time_gap: str  # e.g. "2026-01-25..2026-02-01"
    request: str  # original search query
    comments: List[dict]  # list of {metadata, content}

    def to_amqp_body(self) -> bytes:
        data = {
            "chunk_id": self.chunk_id,
            "source": self.source,
            "time_gap": self.time_gap,
            "request": self.request,
            "comments": self.comments,
        }
        return json.dumps(data, ensure_ascii=False).encode("utf-8")

    @staticmethod
    def new_chunk_id() -> str:
        return str(uuid4())


def comment_to_payload(c: CommentItem, *, link: str) -> dict:
    dt = ensure_utc(c.created_at)
    return {
        "metadata": {
            "item_id": c.item_id,
            "link": link,
            "timestamp": dt.isoformat().replace("+00:00", "Z"),
            "type": "reply" if c.parent_id else "comment",
            "comment_id": c.comment_id,
            "parent_id": c.parent_id,
        },
        "content": {
            "text": c.text,
            "author": c.author_hash or "",
            "likes": c.reactions,
            "reactions": c.reactions,
            "replies": c.replies,
            "resonance": c.resonance,
        },
    }
