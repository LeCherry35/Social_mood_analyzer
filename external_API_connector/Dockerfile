FROM python:3.11-slim

# Встановлюємо системні залежності
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Копіюємо файли для збірки
COPY README.md ./
COPY pyproject.toml ./

# Копіюємо src ПЕРЕД встановленням
COPY ./src ./src

# Встановлюємо uv та залежності
RUN pip install --no-cache-dir uv && \
    uv pip install --system -e .

# Копіюємо .env (НЕ рекомендовано для продакшену!)
COPY .env .env

# Відкриваємо порт
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Запуск
CMD ["uvicorn", "external_api_connector.main:app", "--host", "0.0.0.0", "--port", "8000"]