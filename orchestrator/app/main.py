import uvicorn
from fastapi import FastAPI

from app.api import root
from app.core import lifespan


def create_app() -> FastAPI:
    application = FastAPI(lifespan=lifespan)

    application.include_router(root.router)

    return application


app = create_app()


if __name__ == "__main__":
    uvicorn.run(app)
