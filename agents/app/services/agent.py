from fastapi import Request

from app.core.dependencies import get_llm_client
from app.utils import llm_call


class Agent:
    """Base agent with shared LLM client and llm_call utility."""

    def __init__(self, request: Request) -> None:
        self.llm_client = get_llm_client(request)
        self.llm_call = llm_call
