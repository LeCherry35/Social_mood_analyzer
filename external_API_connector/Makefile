.PHONY: install dev run test lint format docker-build docker-run docker-stop clean health-check docker-health

# Встановлення залежностей
install:
	uv pip install -e ".[dev]"

# Локальний запуск для розробки (тільки localhost)
dev:
	uvicorn external_api_connector.main:app --app-dir=src --reload --host 127.0.0.1 --port 8000

# Запуск сервера (доступний зовні, для production-like)
run:
	uvicorn external_api_connector.main:app --app-dir=src --reload --host 0.0.0.0 --port 8000

# Альтернативний запуск через Python module
run-module:
	PYTHONPATH=src python -m external_api_connector

# Запуск тестів
test:
	PYTHONPATH=src pytest test/ -v

# Запуск тестів з покриттям
test-coverage:
	PYTHONPATH=src pytest test/ -v --cov=external_api_connector --cov-report=html

# Лінтинг
lint:
	ruff check src/ test/

# Виправлення linting помилок
lint-fix:
	ruff check --fix src/ test/

# Форматування
format:
	ruff format src/ test/

# Перевірка типів (якщо використовується mypy)
typecheck:
	mypy src/external_api_connector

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

# Перезапуск Docker контейнера
docker-restart: docker-stop docker-build docker-run

# Перегляд логів Docker контейнера
docker-logs:
	docker logs -f api-connector

# Очистка
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name ".coverage" -delete

# Перевірка health endpoints (потребує jq)
health-check:
	@echo "=== Basic Health Check ==="
	@curl -s http://localhost:8000/health | python -m json.tool
	@echo "\n=== Root Endpoint ==="
	@curl -s http://localhost:8000/ | python -m json.tool

# Детальний health check
health-check-detailed:
	@echo "=== YouTube Health ==="
	@curl -s http://localhost:8000/youtube/comments?video_id=dQw4w9WgXcQ&max_results=1 | python -m json.tool | head -n 20
	@echo "\n=== Facebook Health (потребує RapidAPI key) ==="
	@curl -s "http://localhost:8000/facebook/search/posts?query=test&max_results=1" | python -m json.tool | head -n 20

# Моніторинг health у Docker
docker-health:
	@docker inspect api-connector --format='{{json .State.Health}}' | python -m json.tool

# Швидкий старт (install + run)
quickstart: install run

# Повний перезапуск з очисткою
fresh-start: clean install run

# CI/CD pipeline
ci: lint test

