from fastapi import APIRouter, Request

router = APIRouter()


@router.get("/health")
async def health(request: Request):
    pub = request.app.state.publisher
    # Простий індикатор: підключено чи ні
    connected = pub.is_connected()
    return {
        "status": "ok",
        "dependencies": {
            "rabbitmq": "connected" if connected else "disconnected",
            "youtube_api": "skipped_in_step_1",
            "rapidapi": "skipped_in_step_1",
            "anthropic": "skipped_in_step_1",
        },
    }
