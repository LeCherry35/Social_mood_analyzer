import uvicorn
from fastapi import FastAPI

from app.api import root, agents
from app.core import lifespan


def create_app() -> FastAPI:
    application = FastAPI(lifespan=lifespan)

    application.include_router(root.router)
    application.include_router(agents.router, prefix="", tags=["Agents"])

    return application


app = create_app()


if __name__ == "__main__":
    uvicorn.run(app)