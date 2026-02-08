from fastapi import Request, APIRouter

from app.schemas import RootResponse

router = APIRouter()


@router.get("/", response_model=RootResponse)
def hello(request: Request) -> dict:
    """Root API Endpoint."""
    response = {
        "service": "Orchestrator",
        "apiDocs": f"{request.base_url}docs",
    }
    return response
