from fastapi import APIRouter, Depends, HTTPException, Request

from collector_service.core.config import Settings
from collector_service.core.exceptions import CollectorError, ValidationServiceError, ExternalAPIError
from collector_service.models.api import CollectRequest, CollectResponse
from collector_service.collect_pipeline import run_collect

from collector_service.api.dependencies import (
    get_publisher,
    get_settings_dep,
    get_youtube,
    get_anthropic,
)

from collector_service.messaging.publisher import RabbitPublisher
from collector_service.clients.youtube import YouTubeClient
from collector_service.clients.anthropic import AnthropicValidatorClient

router = APIRouter()


@router.post("/collect", response_model=CollectResponse)
async def collect(
    req: CollectRequest,
    settings: Settings = Depends(get_settings_dep),
    youtube: YouTubeClient = Depends(get_youtube),
    anthropic: AnthropicValidatorClient = Depends(get_anthropic),
    publisher: RabbitPublisher = Depends(get_publisher),
):
    try:
        return await run_collect(
            req=req,
            settings=settings,
            youtube=youtube,
            anthropic=anthropic,
            publisher=publisher,
        )
    except ValidationServiceError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except ExternalAPIError as e:
        # якщо хочеш окремо 502/503 — можна розрізняти, поки 503
        raise HTTPException(status_code=503, detail=f"Collector failed: {e}")
    except CollectorError as e:
        raise HTTPException(status_code=503, detail=f"Collector failed: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {e}")
