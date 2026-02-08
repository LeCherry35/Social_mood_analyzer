from datetime import date, timedelta

from pydantic import BaseModel, Field, model_validator
from typing import List, Optional
from uuid import UUID


def _default_date_from() -> str:
    return (date.today() - timedelta(days=7)).isoformat()


def _default_date_to() -> str:
    return date.today().isoformat()


class CollectRequest(BaseModel):
    query: str = Field(..., min_length=1)
    date_from: str = Field(default_factory=_default_date_from, description="Start of search interval, YYYY-MM-DD")
    date_to: str = Field(default_factory=_default_date_to, description="End of search interval, YYYY-MM-DD")
    top_k: int = Field(default=10, ge=1, le=50)
    sources: List[str] = Field(default_factory=lambda: ["youtube"])
    threshold: float = Field(default=0.6, ge=0.0, le=1.0)
    chunk_size: int = Field(default=2000, ge=200, le=20000)
    max_total_comments: int = Field(default=500, ge=1, le=5000)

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
