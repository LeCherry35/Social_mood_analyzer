"""
Pydantic моделі для Facebook Scraper API (RapidAPI).

Структура аналогічна models/youtube.py для уніфікованості.
API: https://rapidapi.com/social-api1-instagram/api/facebook-scraper3
"""

from typing import List, Dict, Any
from pydantic import BaseModel, Field


# ============================================================
# Post Models
# ============================================================

class FacebookAuthor(BaseModel):
    """Автор поста або коментаря."""
    id: str = ""
    name: str = "Unknown"


class FacebookPost(BaseModel):
    """Один пост з результатів пошуку."""
    post_id: str = ""
    text: str = ""
    text_rich: str = ""
    author: FacebookAuthor = Field(default_factory=FacebookAuthor)
    published_at: str = Field(default="", description="ISO 8601 UTC")
    url: str = ""
    post_type: str = "post"

    # Статистика
    reactions_count: int = 0
    comments_count: int = 0
    shares_count: int = 0
    reactions: Dict[str, Any] = Field(default_factory=dict)


class FacebookSearchResult(BaseModel):
    """Результат пошуку Facebook постів."""
    query: str
    count: int = 0
    posts: List[FacebookPost] = Field(default_factory=list)


# ============================================================
# Comment Models
# ============================================================

class FacebookComment(BaseModel):
    """Один коментар до Facebook поста."""
    comment_id: str = ""
    text: str = ""
    author_display_name: str = "Unknown"
    author_id: str = ""
    like_count: int = 0
    reply_count: int = 0
    published_at: str = Field(default="", description="ISO 8601 UTC")
    parent_id: str = Field(default="", description="ID батьківського коментаря (для replies)")
    post_id: str = Field(default="", description="ID поста, до якого належить коментар")
