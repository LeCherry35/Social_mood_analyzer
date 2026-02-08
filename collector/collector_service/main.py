import asyncio

from fastapi import FastAPI
from contextlib import asynccontextmanager

from collector_service.core.config import get_settings
from collector_service.core.logging import configure_logging
from collector_service.core.exceptions import PublishError

from collector_service.messaging.publisher import RabbitPublisher
from collector_service.clients.youtube import YouTubeClient
from collector_service.clients.anthropic import AnthropicValidatorClient

from collector_service.api.routers.health import router as health_router
from collector_service.api.routers.collect import router as collect_router

import structlog
log = structlog.get_logger()

_RABBIT_CONNECT_RETRIES = 10
_RABBIT_CONNECT_DELAY_SEC = 3


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    configure_logging(settings.log_level)

    # init dependencies
    publisher = RabbitPublisher(settings)
    for attempt in range(1, _RABBIT_CONNECT_RETRIES + 1):
        try:
            await publisher.connect()
            break
        except PublishError as e:
            log.warning("rabbitmq_connect_retry", attempt=attempt,
                        max=_RABBIT_CONNECT_RETRIES, error=str(e))
            if attempt == _RABBIT_CONNECT_RETRIES:
                log.error("rabbitmq_startup_failed_all_retries", error=str(e))
            else:
                await asyncio.sleep(_RABBIT_CONNECT_DELAY_SEC)

    youtube = YouTubeClient(settings=settings)
    anthropic = AnthropicValidatorClient(settings=settings)

    # store in app.state
    app.state.settings = settings
    app.state.publisher = publisher
    app.state.youtube = youtube
    app.state.anthropic = anthropic

    try:
        yield
    finally:
        # close http clients
        await youtube.aclose()
        await anthropic.aclose()

        # close rabbit
        await publisher.close()


def create_app() -> FastAPI:
    app = FastAPI(
        title="Social Mood Analyzer - Collector Service",
        version="0.1.0",
        lifespan=lifespan,
    )
    app.include_router(health_router, tags=["health"])
    app.include_router(collect_router, tags=["collect"])
    return app


app = create_app()
