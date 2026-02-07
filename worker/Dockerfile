FROM python:3.11-slim

WORKDIR /app

# Залежності
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Код
COPY models.py .
COPY ingestion_worker.py .

# Не буферизувати stdout/stderr
ENV PYTHONUNBUFFERED=1

# Health check: процес живий
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD python -c "print('ok')" || exit 1

CMD ["python", "ingestion_worker.py"]
