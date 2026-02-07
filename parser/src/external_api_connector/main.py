"""
FastAPI додаток — External API Connector для Social Mood Analyzer.

Lifespan:
    startup  → підключення до RabbitMQ (optional, graceful degradation)
    shutdown → закриття з'єднання

Роутери:
    /comments/*  — unified збір коментарів (головний)
    /youtube/*   — platform-specific debug endpoints
    /health      — health check
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
import asyncio

from external_api_connector.api.dependencies import set_publisher
from external_api_connector.api.routers import comments, youtube, health
from external_api_connector.core.config import get_settings
from external_api_connector.infrastructure.messaging.rabbitmq_publisher import RabbitMQPublisher

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    App lifespan: startup/shutdown hooks.

    RabbitMQ з'єднання — optional. Якщо broker недоступний,
    сервіс працює в режимі "collect only" без publish.
    """
    settings = get_settings()
    publisher = RabbitMQPublisher(settings)

    # ── Startup ───────────────────────────────────────────────
    max_retries = 5
    for attempt in range(1, max_retries + 1):
        try:
            await publisher.connect()
            set_publisher(publisher)
            logger.info("RabbitMQ publisher connected (attempt %d)", attempt)
            break
        except Exception as exc:
            if attempt < max_retries:
                logger.warning(
                    "RabbitMQ connection attempt %d/%d failed: %s — retrying in 5s",
                    attempt, max_retries, exc,
                )
                await asyncio.sleep(5)
            else:
                logger.warning(
                    "RabbitMQ not available after %d attempts (%s) — running in collect-only mode",
                    max_retries, exc,
                )
                set_publisher(None)
    yield
    
    # ── Shutdown ──────────────────────────────────────────────
    try:
        await publisher.close()
    except Exception:
        pass
    set_publisher(None)
    logger.info("Shutdown complete")


# ================================================================
# APP
# ================================================================

app = FastAPI(
    title="External API Connector",
    description=(
        "Збір коментарів з YouTube, Facebook для Social Mood Analyzer. "
        "Unified interface → RabbitMQ pipeline."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── Роутери ───────────────────────────────────────────────────

app.include_router(
    comments.router,
    prefix="/comments",
    tags=["Comments (Unified)"],
)

app.include_router(
    youtube.router,
    prefix="/youtube",
    tags=["YouTube (Debug)"],
)

app.include_router(
    health.router,
    tags=["Health"],
)


# ── Root ──────────────────────────────────────────────────────

@app.get("/", tags=["Root"])
async def root():
    """API root — список доступних endpoints."""
    return {
        "service": "External API Connector",
        "version": "1.0.0",
        "endpoints": {
            "collect_comments": "POST /comments/collect",
            "list_sources": "GET /comments/sources",
            "youtube_search": "GET /youtube/search",
            "youtube_threads": "GET /youtube/threads/{video_id}",
            "health": "GET /health",
            "docs": "GET /docs",
        },
    }
