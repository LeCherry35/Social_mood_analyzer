.PHONY: install dev test lint format docker-build docker-run docker-stop clean

# Встановлення залежностей
install:
	uv pip install -e ".[dev]"

# Локальний запуск для розробки
dev:
	uvicorn external_api_connector.main:app --app-dir=src --reload --host 127.0.0.1 --port 8000

# Запуск тестів
test:
	PYTHONPATH=src pytest test/ -v

# Лінтинг (якщо є ruff)
lint:
	ruff check src/

# Форматування
format:
	ruff format src/

# Збірка Docker образу
docker-build:
	docker build -t external-api-connector:latest .

# Запуск Docker контейнера
docker-run:
	docker run -d \
		--name api-connector \
		--env-file .env \
		-p 8000:8000 \
		external-api-connector:latest

# Зупинка та видалення контейнера
docker-stop:
	docker stop api-connector || true
	docker rm api-connector || true

# Очистка
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete

# Перевірка health endpoints
health-check:
	@echo "=== Detailed Health Check ==="
	@curl -s http://localhost:8000/health | jq '.'

# Моніторинг health у Docker
docker-health:
	@docker inspect api-connector | jq '.[0].State.Health'