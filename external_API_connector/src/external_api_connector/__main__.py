# src/external_api_connector/__main__.py

"""
CLI entrypoint для запуску FastAPI сервера.

Usage:
    python -m external_api_connector
    
    або з PYTHONPATH:
    PYTHONPATH=src python -m external_api_connector
"""

import sys
import os
from pathlib import Path

# Додаємо src/ до Python path якщо запускаємо з кореня проєкту
project_root = Path(__file__).parent.parent.parent
src_path = project_root / "src"
if src_path.exists():
    sys.path.insert(0, str(src_path))

import uvicorn


def main():
    """
    Запуск FastAPI через uvicorn.
    
    Конфігурація:
        - Host: 0.0.0.0 (доступний ззовні)
        - Port: 8000
        - Reload: True (для розробки)
        - Log level: info
    """
    uvicorn.run(
        "external_api_connector.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )


if __name__ == "__main__":
    main()