import asyncio
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from anthropic import Client
from motor.motor_asyncio import AsyncIOMotorClient

from app.core import logger
from app.core.config import settings
from app.services.rabbit_consumer import run_rabbit_consumer


async def _ensure_mongo_collections(db) -> None:
    # Ensure MongoDB collections exist (created lazily on first use otherwise)
    try:
        existing = set(await db.list_collection_names())
        required = {
            settings.MONGODB_SOURCES_COLLECTION,
            settings.MONGODB_ANALYTICS_COLLECTION,
        }
        for name in required - existing:
            try:
                await db.create_collection(name)
                logger.info(f"MongoDB collection created: {name}")
            except Exception as e:
                # If collection already exists due to race, ignore
                logger.warning(f"MongoDB create_collection warning for {name}: {e}")
    except Exception as e:
        logger.error(f"Failed to ensure MongoDB collections: {e}")
        # Do not raise to allow app startup; inserts will still auto-create


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    # Initialize LLM client (optional)
    api_key = settings.INFERENCE_API_KEY
    client_kwargs = {}
    if api_key:
        client_kwargs["api_key"] = api_key
    app.state.llm_client = Client(**client_kwargs)
    logger.info("LLM client initialized.")

    # Initialize MongoDB client
    app.state.mongo_client = AsyncIOMotorClient(settings.MONGODB_URI)
    app.state.mongo_db = app.state.mongo_client[settings.MONGODB_DATABASE]
    # Prepare collections (sources and analytics)
    await _ensure_mongo_collections(app.state.mongo_db)
    app.state.mongo_sources_col = app.state.mongo_db[settings.MONGODB_SOURCES_COLLECTION]
    app.state.mongo_analytics_col = app.state.mongo_db[settings.MONGODB_ANALYTICS_COLLECTION]
    logger.info(
        f"MongoDB initialized. DB={settings.MONGODB_DATABASE}, "
        f"sources={settings.MONGODB_SOURCES_COLLECTION}, "
        f"analytics={settings.MONGODB_ANALYTICS_COLLECTION}"
    )

    # Start RabbitMQ consumer in background
    app.state.consumer_task = asyncio.create_task(run_rabbit_consumer(app))
    logger.info("RabbitMQ consumer task started.")

    # Expose config
    app.state.config = settings

    try:
        yield
    finally:
        # Stop consumer task
        consumer_task = getattr(app.state, "consumer_task", None)
        if consumer_task:
            consumer_task.cancel()
            try:
                await consumer_task
            except asyncio.CancelledError:
                pass
            logger.info("RabbitMQ consumer task cancelled.")

        # Close RabbitMQ connection if set by consumer
        rabbit_conn = getattr(app.state, "rabbit_connection", None)
        if rabbit_conn:
            try:
                await rabbit_conn.close()
                logger.info("RabbitMQ connection closed.")
            except Exception as e:
                logger.error(f"Error closing RabbitMQ connection: {e}")

        # Close MongoDB client
        mongo_client = getattr(app.state, "mongo_client", None)
        if mongo_client:
            try:
                mongo_client.close()  # Motor close is sync
                logger.info("MongoDB client closed.")
            except Exception as e:
                logger.error(f"Error closing MongoDB client: {e}")