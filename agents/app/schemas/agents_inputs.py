from typing import Any, Dict

from pydantic import BaseModel, Field


class FirstStepPayload(BaseModel):
    id: str = Field(...)
    content: str = Field(...)


class SecondStepPayload(BaseModel):
    topic_id: str = Field(...)
    content: str = Field(...)
    topic: Dict[str, Any] = Field(...)
