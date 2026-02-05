"""CLI entrypoint для запуску FastAPI сервера"""
import uvicorn

def main():
    """Запуск FastAPI через uvicorn"""
    uvicorn.run(
        "external_api_connector.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    main()