"""
CLI entrypoint для запуску FastAPI сервера.

Usage:
    python -m external_api_connector
    PYTHONPATH=src python -m external_api_connector
"""

import uvicorn

from external_api_connector.core.config import get_settings


def main():
    settings = get_settings()
    uvicorn.run(
        "external_api_connector.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=(settings.environment == "development"),
        log_level=settings.log_level,
    )


if __name__ == "__main__":
    main()
