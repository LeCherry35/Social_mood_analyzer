from datetime import date, timedelta

from pydantic import BaseModel, Field, model_validator
from typing import List, Optional
from uuid import UUID

from collector_service.core.config import get_settings


def _default_date_from() -> str:
    return (date.today() - timedelta(days=7)).isoformat()


def _default_date_to() -> str:
    return date.today().isoformat()


class CollectRequest(BaseModel):
    query: str = Field(..., min_length=1)
    date_from: str = Field(default_factory=_default_date_from, description="Start of search interval, YYYY-MM-DD")
    date_to: str = Field(default_factory=_default_date_to, description="End of search interval, YYYY-MM-DD")
    top_k: int = Field(default_factory=lambda: get_settings().default_top_k, ge=1, le=50)
    sources: List[str] = Field(default_factory=lambda: ["youtube"])
    threshold: float = Field(default_factory=lambda: get_settings().default_threshold, ge=0.0, le=1.0)
    chunk_size: int = Field(default_factory=lambda: get_settings().default_chunk_size, ge=200, le=20000)
    max_total_comments: int = Field(default_factory=lambda: get_settings().default_max_total_comments, ge=1, le=5000)

    @model_validator(mode="after")
    def _validate_dates(self):
        try:
            d_from = date.fromisoformat(self.date_from)
            d_to = date.fromisoformat(self.date_to)
        except ValueError:
            raise ValueError("date_from / date_to must be YYYY-MM-DD")
        if d_from > d_to:
            raise ValueError("date_from must be <= date_to")
        return self


class CollectResponse(BaseModel):
    batch_id: UUID
    items_found: int
    items_relevant: int
    comments_extracted: int
    chunks_published: int


class ErrorResponse(BaseModel):
    detail: str
    code: Optional[str] = None
