.PHONY: install dev run test test-unit test-integration test-coverage \
        lint format clean infra-up infra-down health-check \
        docker-build docker-up docker-down docker-logs docker-restart \
        smoke-test ci

# ============================================================
# SETUP
# ============================================================

install:
	uv sync

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name ".coverage" -delete 2>/dev/null || true

# ============================================================
# LOCAL DEV (parser only)
# ============================================================

dev:
	uv run uvicorn external_api_connector.main:app --app-dir=src --reload --host 127.0.0.1 --port 8000

run:
	uv run uvicorn external_api_connector.main:app --app-dir=src --host 0.0.0.0 --port 8000

# ============================================================
# TESTS
# ============================================================

# Unit tests — без залежностей, швидкі
test-unit:
	uv run pytest tests/unit/ -v

# Integration tests — потребує infra-up
test-integration: infra-up
	uv run pytest tests/integration/ -v --timeout=60

# Все разом
test: test-unit test-integration

# Coverage
test-coverage:
	uv run pytest tests/ -v --cov=external_api_connector --cov-report=html --cov-report=term-missing

# ============================================================
# QUALITY
# ============================================================

lint:
	uv run python -m ruff check src/ tests/

format:
	uv run python -m ruff format src/ tests/

# ============================================================
# INFRASTRUCTURE (тільки RabbitMQ + MongoDB для integration tests)
# ============================================================

# docker-compose.yaml лежить на рівень вище (project root)
COMPOSE_FILE := $(shell cd .. && pwd)/docker-compose.yaml

infra-up:
	docker compose -f $(COMPOSE_FILE) up -d mongo rabbitmq
	@echo "Waiting for MongoDB to become healthy..."
	@for i in 1 2 3 4 5 6 7 8 9 10 11 12; do \
		docker inspect --format='{{.State.Health.Status}}' mongo 2>/dev/null | grep -q healthy && break; \
		echo "  attempt $$i/12 — waiting 5s..."; \
		sleep 5; \
	done
	@docker inspect --format='{{.State.Health.Status}}' mongo | grep -q healthy || \
		(echo "ERROR: MongoDB failed to start"; docker compose -f $(COMPOSE_FILE) logs mongo; exit 1)
	@echo "MongoDB: healthy"
	@echo "Waiting for RabbitMQ to become healthy..."
	@for i in 1 2 3 4 5 6 7 8 9 10 11 12; do \
		docker inspect --format='{{.State.Health.Status}}' rabbitmq 2>/dev/null | grep -q healthy && break; \
		echo "  attempt $$i/12 — waiting 5s..."; \
		sleep 5; \
	done
	@docker inspect --format='{{.State.Health.Status}}' rabbitmq | grep -q healthy || \
		(echo "ERROR: RabbitMQ failed to start"; docker compose -f $(COMPOSE_FILE) logs rabbitmq; exit 1)
	@echo "RabbitMQ: healthy"
	@echo "Infrastructure ready."

infra-down:
	docker compose -f $(COMPOSE_FILE) down -v

# ============================================================
# DOCKER (повний стек)
# ============================================================

docker-build:
	docker compose -f $(COMPOSE_FILE) build

docker-up: docker-build
	docker compose -f $(COMPOSE_FILE) up -d
	@echo "Waiting for all services..."
	@sleep 10
	@docker compose -f $(COMPOSE_FILE) ps

docker-down:
	docker compose -f $(COMPOSE_FILE) down -v

docker-logs:
	docker compose -f $(COMPOSE_FILE) logs -f parser worker

docker-restart: docker-down docker-up

# ============================================================
# HEALTH & SMOKE
# ============================================================

health-check:
	@echo "=== Health ==="
	@curl -sf http://localhost:8000/health | python -m json.tool
	@echo "\n=== Sources ==="
	@curl -sf http://localhost:8000/comments/sources | python -m json.tool

# Мінімальний smoke test після docker-up
smoke-test:
	@echo "=== 1. Health ==="
	@curl -sf http://localhost:8000/health | python -m json.tool
	@echo "\n=== 2. Sources ==="
	@curl -sf http://localhost:8000/comments/sources | python -m json.tool
	@echo "\n=== 3. Collect (YouTube, no publish) ==="
	@curl -sf -X POST http://localhost:8000/comments/collect \
		-H "Content-Type: application/json" \
		-d '{"source":"youtube","query":"test","top_k":1,"publish_to_rabbitmq":false}' \
		| python -m json.tool | head -20
	@echo "\n=== 4. Invalid source (expect 422) ==="
	@curl -s -o /dev/null -w "%{http_code}" -X POST http://localhost:8000/comments/collect \
		-H "Content-Type: application/json" \
		-d '{"source":"twitter","query":"test"}' \
		| grep -q 422 && echo "PASS: Got 422" || echo "FAIL: Expected 422"

# ============================================================
# CI
# ============================================================

ci: lint test-unit