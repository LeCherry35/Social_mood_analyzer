# ============================================================
# Stage 1: Builder — встановлення залежностей
# ============================================================
FROM python:3.11-slim AS builder

WORKDIR /build

# Системні залежності для компіляції (aio-pika/aiormq потребують)
RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc && \
    rm -rf /var/lib/apt/lists/*

COPY pyproject.toml README.md ./
COPY src/ ./src/

# Встановлюємо залежності у віртуальне середовище
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir .


# ============================================================
# Stage 2: Runtime — мінімальний образ
# ============================================================
FROM python:3.11-slim AS runtime

WORKDIR /app

# Копіюємо venv з builder
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Копіюємо код додатку
COPY src/ ./src/

# PYTHONPATH щоб external_api_connector був importable
ENV PYTHONPATH="/app/src"

# Не буферизувати stdout/stderr (логи видно одразу)
ENV PYTHONUNBUFFERED=1

# Порт FastAPI
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health').read()" \
    || exit 1

# Запуск через uvicorn напряму (не через __main__ — більше контролю)
CMD ["uvicorn", "external_api_connector.main:app", \
     "--host", "0.0.0.0", \
     "--port", "8000", \
     "--log-level", "info", \
     "--no-access-log"]
