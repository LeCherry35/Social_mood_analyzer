FROM python:3.12-slim

WORKDIR /app

# 1) uv
RUN pip install --no-cache-dir uv

# 2) Спочатку метадані залежностей (краще кешується)
COPY pyproject.toml uv.lock ./

# 3) Поставити залежності (production)
RUN uv sync --frozen --no-dev

# 4) Код
COPY collector_service/ collector_service/

EXPOSE 8000

# 5) Запуск через uv -> гарантовано бачить venv
CMD ["uv", "run", "uvicorn", "collector_service.main:app", "--host", "0.0.0.0", "--port", "8000"]
