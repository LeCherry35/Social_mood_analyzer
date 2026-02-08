from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from anthropic import AsyncClient

from app.core import logger
from app.core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    api_key = settings.INFERENCE_API_KEY

    client_kwargs = {}
    if api_key:
        client_kwargs["api_key"] = api_key

    app.state.llm_client = AsyncClient(**client_kwargs)
    logger.info(f"LLM client initialized.")

    app.state.config = settings
    yield
