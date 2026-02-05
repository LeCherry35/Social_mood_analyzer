from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config.settings import settings
from .routes.health import router as health_router
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Social Mood Analyzer - Agent Service",
    description="FastAPI agent service for social media sentiment analysis",
    version="1.0.0"
)

# Configure CORS
origins = [settings.FRONTEND_URL]

if settings.ENVIRONMENT == "development":
    origins.append("http://localhost:3000")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health_router, tags=["health"])


@app.get("/")
async def root():
    """Root endpoint returning service information."""
    return {
        "service": "Social Mood Analyzer - Agent Service",
        "version": "1.0.0",
        "status": "running"
    }


@app.on_event("startup")
async def startup_event():
    """Log service startup."""
    logger.info(f"🚀 Agent service starting on port {settings.PORT}")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"Frontend URL: {settings.FRONTEND_URL}")


@app.on_event("shutdown")
async def shutdown_event():
    """Handle graceful shutdown."""
    logger.info("Agent service shutting down...")
