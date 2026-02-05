from datetime import datetime, timezone
from fastapi import APIRouter
import time

router = APIRouter()

# Track service start time for uptime calculation
start_time = time.time()


@router.get("/health")
async def health_check():
    """Health check endpoint matching node-api format."""
    from ..config.settings import settings

    return {
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "uptime": time.time() - start_time,
        "environment": settings.ENVIRONMENT,
        "mongodb": "disconnected"
    }
