"""
Pydantic моделі для YouTube Data API v3 відповідей.
Типізація замість dict'ів — валідація на вході, автокомпліт в IDE.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


# ============================================================
# Search Results
# ============================================================

class YouTubeVideoItem(BaseModel):
    """Одне відео з результатів пошуку."""
    video_id: str
    title: str = ""
    description: str = ""
    published_at: str = ""
    channel_title: str = ""
    channel_id: str = ""
    thumbnails: Dict[str, Any] = Field(default_factory=dict)


class YouTubeSearchResult(BaseModel):
    """Результат пошуку YouTube відео."""
    query: str
    count: int = 0
    videos: List[YouTubeVideoItem] = Field(default_factory=list)


# ============================================================
# Comment Threads
# ============================================================

class YouTubeComment(BaseModel):
    """Один коментар (top-level або reply)."""
    comment_id: str = ""
    text: str = ""
    author_display_name: str = "Unknown"
    author_channel_url: str = ""
    author_channel_id: str = ""
    like_count: int = 0
    published_at: str = ""
    updated_at: str = ""
    parent_id: str = Field(default="", description="ID батьківського коментаря (для replies)")
    video_id: str = ""


class YouTubeCommentThread(BaseModel):
    """
    Thread = top-level коментар + його replies.
    YouTube API повертає до 5 replies inline.
    Для решти потрібен окремий comments.list запит.
    """
    thread_id: str = ""
    top_comment: YouTubeComment
    total_reply_count: int = 0
    replies: List[YouTubeComment] = Field(default_factory=list)
    has_more_replies: bool = Field(
        default=False,
        description="True якщо є більше replies ніж повернено inline"
    )


# ============================================================
# Pagination state
# ============================================================

class PaginationState(BaseModel):
    """Стан пагінації для будь-якого YouTube API endpoint."""
    next_page_token: Optional[str] = None
    total_results: int = 0
    results_per_page: int = 0
    pages_fetched: int = 0
