from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal, Optional


Source = Literal["youtube", "facebook"]


@dataclass(frozen=True)
class CandidateItem:
    source: Source
    item_id: str
    url: str
    title: str
    published_at: datetime  # should be tz-aware
    channel_id: str = ""
    description: str = ""
    tags: tuple[str, ...] = ()


@dataclass(frozen=True)
class ScoredItem:
    candidate: CandidateItem
    score: float  # 0..1


@dataclass(frozen=True)
class CommentItem:
    source: Source
    item_id: str  # video_id / post_id
    comment_id: str
    parent_id: Optional[str]  # thread id / parent comment id
    author: str
    text: str
    created_at: datetime  # tz-aware

    reactions: int = 0
    replies: int = 0

    # YouTube metadata
    author_channel_url: Optional[str] = None
    author_channel_id: Optional[str] = None

    # derived fields after pipeline steps
    author_hash: Optional[str] = None
    resonance: Optional[float] = None

    def with_updates(
        self,
        *,
        author: Optional[str] = None,
        text: Optional[str] = None,
        created_at: Optional[datetime] = None,
        reactions: Optional[int] = None,
        replies: Optional[int] = None,
        author_channel_url: Optional[str] = None,
        author_channel_id: Optional[str] = None,
        author_hash: Optional[str] = None,
        resonance: Optional[float] = None,
    ) -> "CommentItem":
        # dataclass frozen -> return a new instance
        return CommentItem(
            source=self.source,
            item_id=self.item_id,
            comment_id=self.comment_id,
            parent_id=self.parent_id,
            author=self.author if author is None else author,
            text=self.text if text is None else text,
            created_at=self.created_at if created_at is None else created_at,
            reactions=self.reactions if reactions is None else reactions,
            replies=self.replies if replies is None else replies,
            author_channel_url=self.author_channel_url if author_channel_url is None else author_channel_url,
            author_channel_id=self.author_channel_id if author_channel_id is None else author_channel_id,
            author_hash=self.author_hash if author_hash is None else author_hash,
            resonance=self.resonance if resonance is None else resonance,
        )


def ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        # якщо десь прилетить naive — трактуємо як UTC, щоб не було вибухів у пайплайні
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)
