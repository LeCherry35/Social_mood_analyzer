from pydantic import BaseModel, Field


class RootResponse(BaseModel):
    service: str = Field(..., examples=["Agents"])
    apidocs: str = Field(..., alias="apiDocs", examples=["http://localhost:8000/docs"])
