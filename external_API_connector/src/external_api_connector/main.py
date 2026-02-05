# src/external_api_connector/main.py

"""
FastAPI додаток для External API Connector.
"""

from fastapi import FastAPI
from external_api_connector.routers import youtube, facebook, health

app = FastAPI(
    title="External API Connector",
    description="Unified API for YouTube, Facebook, Instagram, TikTok",
    version="0.2.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# ========== Реєстрація роутерів ==========

app.include_router(
    youtube.router,
    prefix="/youtube",
    tags=["YouTube"]
)

app.include_router(
    facebook.router,
    prefix="/facebook",
    tags=["Facebook"]
)

app.include_router(
    health.router,
    tags=["Health"]
)


# ========== Root endpoint ==========

@app.get("/")
async def root():
    """API root endpoint з інформацією про доступні сервіси."""
    return {
        "service": "External API Connector",
        "version": "0.2.0",
        "endpoints": {
            "youtube": "/youtube",
            "facebook": "/facebook",
            "docs": "/docs",
            "health": "/health"
        }
    }