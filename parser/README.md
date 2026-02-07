# Social Mood Analyzer (Parser)
Система збору коментарів із соціальних платформ.
Архітектура: Parser (FastAPI) збирає коментарі з YouTube/Facebook → публікує у RabbitMQ → Worker споживає та зберігає у MongoDB.
```
Client ──▶ Parser (:8000) ──▶ RabbitMQ ──▶ Worker ──▶ MongoDB
               │                                         │
               └── YouTube/Facebook APIs                 └── comments_raw
```

[Архітектурне рішення](https://drive.google.com/file/d/1qEEmQI5HcPDL9m1rQiMKE63uy82Rm3wk/view?usp=sharing)

## Структура проєкту
```
Social_mood_analyzer/
│
├── parser/                              # Producer (External API Connector)
│   ├── src/
│   │   └── external_api_connector/
│   │       ├── core/
│   │       │   ├── config.py            # Pydantic Settings — єдине джерело env-змінних
│   │       │   └── exceptions.py        # Ієрархія помилок (AppError → APIClientError → ...)
│   │       │
│   │       ├── models/
│   │       │   ├── youtube.py           # YouTubeVideoItem, YouTubeComment, YouTubeCommentThread
│   │       │   ├── facebook.py          # FacebookPost, FacebookComment, FacebookAuthor
│   │       │   └── rabbitmq.py          # MessageEnvelope, CollectionResult — контракт з worker
│   │       │
│   │       ├── clients/                 # HTTP-клієнти зовнішніх API
│   │       │   ├── base_client.py       # Абстрактний клієнт (retry, timeout, error handling)
│   │       │   ├── youtube/
│   │       │   │   ├── client.py        # search_videos(), fetch_all_comment_threads()
│   │       │   │   ├── transformers.py  # YouTubeComment → MessageEnvelope
│   │       │   │   └── constants.py     # MAX_TOTAL_COMMENTS, DEFAULT_*
│   │       │   └── facebook/
│   │       │       ├── client.py        # search_posts(), get_post_comments()
│   │       │       ├── transformers.py  # FacebookComment → MessageEnvelope
│   │       │       └── constants.py
│   │       │
│   │       ├── services/                # Бізнес-логіка збору
│   │       │   ├── aggregator.py        # Unified: dispatch по source (youtube/facebook)
│   │       │   └── youtube_aggregator.py # Оркестрація: search → threads → replies → envelopes
│   │       │
│   │       ├── infrastructure/
│   │       │   └── messaging/
│   │       │       ├── rabbitmq_publisher.py  # Connect, topology, publish (persistent + confirms)
│   │       │       └── message_factory.py     # MessageEnvelope → JSON bytes + AMQP headers
│   │       │
│   │       ├── api/
│   │       │   ├── dependencies.py      # FastAPI DI: clients, aggregator, publisher
│   │       │   └── routers/
│   │       │       ├── comments.py      # POST /comments/collect — головний endpoint
│   │       │       ├── youtube.py       # GET /youtube/search, /youtube/threads/{id} (debug)
│   │       │       └── health.py        # GET /health — статус з'єднань
│   │       │
│   │       ├── utils/
│   │       │   └── datetime_utils.py    # normalize_to_utc() для ISO 8601 / date-only
│   │       │
│   │       └── main.py                  # FastAPI app, lifespan (RabbitMQ connect/close)
│   │
│   ├── tests/
│   │   ├── unit/                        # Без зовнішніх залежностей, mocked HTTP
│   │   │   ├── test_models.py
│   │   │   ├── test_transformers_youtube.py
│   │   │   ├── test_transformers_facebook.py
│   │   │   ├── test_message_factory.py
│   │   │   ├── test_youtube_client.py   # respx-mocked
│   │   │   ├── test_facebook_client.py  # respx-mocked
│   │   │   ├── test_aggregator.py       # mocked clients
│   │   │   ├── test_datetime_utils.py
│   │   │   ├── test_config.py
│   │   │   └── test_exceptions.py
│   │   └── integration/                 # Потребує Docker (RabbitMQ + MongoDB)
│   │       ├── test_rabbitmq_publisher.py
│   │       └── test_api_endpoints.py
│   │
│   ├── Makefile                         # dev, test-unit, test-integration, smoke-test, docker-*
│   ├── Dockerfile                       # Multi-stage: builder (pip install) → runtime (slim)
│   ├── pyproject.toml                   # Dependencies: fastapi, aio-pika, httpx, pydantic
│   └── .env                             # YOUTUBE_API_KEY, RAPIDAPI_KEY (не в git)
│
├── worker/                              # Consumer (Ingestion Worker)
│   ├── ingestion_worker.py              # RabbitMQ consume → validate → upsert MongoDB → ACK/NACK
│   ├── models.py                        # MessageEnvelope (standalone — worker не залежить від parser)
│   ├── tests/
│   │   ├── unit/
│   │   │   └── test_models.py           # to_mongo_document(), validate_schema()
│   │   └── integration/
│   │       └── test_worker_pipeline.py  # Publish → consume → MongoDB (потребує Docker)
│   ├── Dockerfile                       # python:3.11-slim, pip install
│   └── requirements.txt                 # aio-pika, motor, pydantic (мінімальний набір)
│
├── docker-compose.yaml                  # Повний стек: mongo, rabbitmq, parser, worker
└── README.md
```
## Вимоги

- Docker >= 20.10 та Docker Compose
- Python >= 3.11, uv (для локальної розробки)
- YouTube Data API v3 ключ
  
## Швидкий старт
```
1. Налаштування API ключів
cd parser
cp .env.example .env

2. Вписати у parser/.env:
YOUTUBE_API_KEY=your_youtube_data_api_v3_key

3. Запуск повного стека
cd Social_mood_analyzer
docker compose up -d

Перевірка
# Parser API
curl -s http://localhost:8000/health | python3 -m json.tool

# Очікувано:
# { "status": "healthy", "checks": { "youtube_api_key": "configured", rabbitmq": "connected" } }
```

```
4. Перший запит на збір коментарів
curl -X POST http://localhost:8000/comments/collect \
  -H "Content-Type: application/json" \
  -d '{
  "source": "youtube",
  "query": "Хакатон",
  "top_k": 2,
  "max_threads_per_video": 20,
  "max_comments": 50,
  "comment_order": "time",
  "search_order": "relevance",
  "fetch_all_replies": true,
  "published_after": "2026-02-06T00:00:00Z",
  "published_before": "2026-02-07T23:59:59Z",
  "publish_to_rabbitmq": true
}' | python3 -m json.tool
```

```
5. Перевірка даних у MongoDB
docker exec -it mongo mongosh \
  "mongodb://root:imnotthepassword@localhost:27017/social_mood_analyzer?authSource=admin" \
  --eval "db.comments_raw.countDocuments({})"

Кількість має дорівнювати rabbitmq_published з відповіді API
```

```
Доступи
Сервіс                     URL                     Логін / Пароль
Parser API (Swagger)   http://localhost:8000/docs    — 
RabbitMQ Management    http://localhost:15672      guest / guest MongoDB                localhost:27017             root / imnotthepassword
```

MongoDB connection string для VS Code:
```
mongodb://root:imnotthepassword@localhost:27017/?authSource=admin
```
## API Endpoints

POST /comments/collect — збір коментарів

```
{
  "source": "youtube",
  "query": "search text",
  "top_k": 5,
  "max_threads_per_video": 20,
  "fetch_all_replies": true,
  "comment_order": "time",
  "search_order": "relevance",
  "published_after": "2026-02-01T00:00:00Z",
  "published_before": "2026-02-07T23:59:59Z",
  "publish_to_rabbitmq": true
}
```

Відповідь містить total_comments, rabbitmq_published, rabbitmq_failed, масив messages (MessageEnvelope).

GET /comments/sources — доступні платформи

GET /health — статус сервісу та з'єднань

GET /youtube/search?query=...&max_results=5 — debug: пошук відео

GET /youtube/threads/{video_id} — debug: коментарі до відео

Повна документація: http://localhost:8000/docs (Swagger UI) або http://localhost:8000/redoc.

---

## Локальна розробка (без Docker для parser)
### Parser
```
cd parser
uv sync                # встановлення залежностей
cp .env.example .env   # заповнити YOUTUBE_API_KEY
make dev               # uvicorn з hot-reload на :8000
```
### Для роботи з RabbitMQ та MongoDB підняти інфраструктуру:
```
make infra-up   # docker compose up -d mongo rabbitmq
make dev         # parser з hot-reload
```
## Worker
### Worker запускається окремо (інший мікросервіс):
```
cd worker
pip install -r requirements.txt
RABBITMQ_URI=amqp://guest:guest@localhost:5672/ \
MONGODB_URI="mongodb://root:imnotthepassword@localhost:27017/social_mood_analyzer?authSource=admin" \
python ingestion_worker.py
```
---

## Тестування
### Unit-тести (без Docker, швидко)
```
cd parser
make test-unit       # pytest tests/unit/ -v
```
Покривають: моделі, трансформери, datetime utils, config, MessageFactory, API clients (mocked HTTP), aggregator (mocked clients).

---

### Integration-тести (потребують RabbitMQ + MongoDB)
```
make test-integration   # автоматично підніме infra, запустить pytest tests/integration/
```
Покривають: RabbitMQ publisher (connect, topology, publish/consume), API endpoints (TestClient).

### Worker-тести
```
bashcd worker
pytest tests/unit/ -v          # models, schema validation
pytest tests/integration/ -v   # повний pipeline: publish → consume → MongoDB
```
### Coverage
```
bashcd parser
make test-coverage   # pytest --cov з HTML-звітом у htmlcov/
```
### Smoke-тест (після docker compose up)
```
bashcd parser
make smoke-test
```
Запускає: health check → sources → collect (без publish) → перевірка 422 на невалідний source.

---

## Конфігурація
```
parser/.env
env# Обов'язкові
YOUTUBE_API_KEY=...
```
Опційні
```
RAPIDAPI_KEY=...                    # Facebook/Instagram (RapidAPI)
RABBITMQ_URI=amqp://guest:guest@rabbitmq:5672/
MONGODB_URI=mongodb://root:imnotthepassword@mongo:27017/social_mood_analyzer?authSource=admin
HTTP_TIMEOUT=15.0
LOG_LEVEL=info
```

docker-compose.yaml (environment)

Worker конфігурується через environment у docker-compose:
```
yamlRABBITMQ_URI: amqp://guest:guest@rabbitmq:5672/
MONGODB_URI: mongodb://root:imnotthepassword@mongo:27017/social_mood_analyzer?authSource=admin
RABBITMQ_QUEUE: comments.q
MONGO_DB_NAME: social_mood_analyzer
MONGO_COLLECTION: comments_raw
```

Масштабування worker'ів
```
bashdocker compose up -d --scale worker=3
```

RabbitMQ автоматично розподілить повідомлення між worker'ами (round-robin). 

Кожен worker бере до prefetch_count=10 повідомлень одночасно.

---

## Корисні команди
```
bash# Логи parser + worker
docker compose logs -f parser worker

# Перезапуск
docker compose restart parser worker

# Повний cleanup (видаляє volumes!)
docker compose down -v

# Перевірка черг RabbitMQ
docker exec -it rabbitmq rabbitmqctl list_queues name messages consumers

# Запит до MongoDB
docker exec -it mongo mongosh \
  "mongodb://root:imnotthepassword@localhost:27017/social_mood_analyzer?authSource=admin" \
  --eval "db.comments_raw.countDocuments({})"
  ```