# Collector Service — Technical Report

**Social Mood Analyzer / Hack SoftServe**  
**February 2026**

---

## 1. Overview

**Collector Service** is a FastAPI-based microservice responsible for collecting, validating, processing, and anonymizing comments from social platforms. Currently, **YouTube** is supported as a data source.

The service:
- Searches videos by query and date range
- Validates relevance using an LLM (Anthropic Claude)
- Collects comments and replies
- Processes and anonymizes data
- Publishes structured chunks to RabbitMQ for downstream sentiment and discourse analysis

### Key Features

- Asynchronous architecture (`asyncio`, `httpx`, `aio-pika`)
- LLM-based relevance validation before comment collection
- Full anonymization of personal data (PII)
- Fault tolerance with exponential backoff retries
- Dead Letter Queue (DLQ)
- Structured logging via `structlog`

---

## 2. Implemented Scenarios

### Main Scenario: `POST /collect`

The service implements a single end-to-end scenario consisting of **7 sequential stages**:

1. **Video search** — YouTube `/search` using query and `date_from..date_to`
2. **Enrichment** — YouTube `/videos` to fetch `description` and `tags`
3. **LLM validation** — relevance scoring (0.0–1.0) using title, description, tags
4. **Filtering** — keep videos with `score >= threshold`, deduplication
5. **Comment collection** — comments and replies with pagination
6. **Processing pipeline** — normalization, anonymization, resonance, chunking
7. **Publishing** — send processed chunks to RabbitMQ

### Auxiliary Endpoints

- `GET /health` — service health check

---

## 3. Processing Pipeline

### Stage 5: Comment Processing

The processing pipeline consists of **4 steps**:

- **Normalize**  
  Text cleanup, whitespace normalization, UTC timestamp conversion, counter validation

- **Anonymize**  
  SHA256 hashing of author names (with salt), removal of PII:
  - emails
  - URLs
  - phone numbers
  - social handles (`@user`)

- **Resonance**  
  Engagement metric:
  ```
  resonance = log(1 + reactions) + 0.5 * log(1 + replies)
  ```

- **Chunking**  
  Group comments by video and split into size-limited chunks

---

## 4. Enrichment & LLM Relevance Validation

### Stage 1.5: Candidate Enrichment

After `/search`, only minimal metadata is available. The service enriches candidates via `/videos`:

- Endpoint: `YouTube /videos?part=snippet&id=<ids>`
- Batch size: up to 50 videos per request
- Added fields: `description`, `tags`

### Stage 2: LLM Relevance Validation

#### System Prompt

```
You are a relevance scorer. For each video, assess how relevant it is to the query based on its title, description, and tags.

Return ONLY a valid JSON array.
No markdown, no code fences, no explanations.
```

#### Score Calibration

- **0.85–1.0** — directly about the query (core subject)
- **0.60–0.84** — related or adjacent topic
- **0.30–0.59** — keyword overlap, different context
- **0.00–0.29** — unrelated

#### User Prompt Template

```
Query:
<user_query>

Items:
[{"item_id":"abc123","title":"Video Title","source":"youtube","description":"...","tags":["tag1","tag2"]}]

Return JSON array like:
[{"item_id":"abc123","score":0.72}]
```

#### Post-processing

1. Extract text from LLM response
2. Remove markdown fences if present
3. Parse JSON array
4. Clamp scores to `[0.0, 1.0]`
5. Filter by threshold
6. Deduplicate by `item_id`

#### Retry Strategy

- Retries on HTTP 429 with exponential backoff
- Max attempts: `RETRY_MAX_ATTEMPTS` (default: 3)
- Other errors stop the pipeline

---

## 5. Input API

### Endpoint

```
POST /collect
Content-Type: application/json
```

### Request Schema

```json
{
  "query": "search text",
  "date_from": "2026-01-25",
  "date_to": "2026-02-01",
  "top_k": 10,
  "sources": ["youtube"],
  "threshold": 0.6,
  "chunk_size": 2000,
  "max_total_comments": 500
}
```

### Response

```json
{
  "batch_id": "550e8400-e29b-41d4-a716-446655440000",
  "items_found": 10,
  "items_relevant": 7,
  "comments_extracted": 234,
  "chunks_published": 12
}
```

---

## 6. RabbitMQ Output Format

### Queue Configuration

- Exchange: `comments.exchange` (DIRECT, durable)
- Queue: `comments.chunks.q` (durable)
- DLX: `comments.dlx`
- DLQ: `comments.chunks.dlq`

### Chunk Message Schema

```json
{
  "id": "uuid",
  "source": "youtube",
  "time_gap": "2026-01-25..2026-02-01",
  "request": "original query",
  "content": [
    {
      "metadata": {
        "item_id": "videoId",
        "link": "https://youtube.com/...",
        "timestamp": "2026-02-01T10:30:00Z",
        "type": "comment",
        "comment_id": "...",
        "parent_id": null
      },
      "comment": {
        "text": "Cleaned comment text",
        "author": "sha256_hash",
        "likes": 42,
        "reactions": 42,
        "replies": 3,
        "resonance": 3.892
      }
    }
  ]
}
```

---

## 7. Configuration

### Environment Variables

```env
APP_ENV=local
LOG_LEVEL=INFO

RABBITMQ_URL=amqp://guest:guest@rabbitmq:5672/
RABBITMQ_EXCHANGE=comments.exchange
RABBITMQ_QUEUE=comments.chunks.q
RABBITMQ_DLX=comments.dlx
RABBITMQ_DLQ=comments.chunks.dlq

YOUTUBE_API_KEY=your_api_key
YOUTUBE_BASE_URL=https://www.googleapis.com/youtube/v3

ANTHROPIC_API_KEY=your_api_key
ANTHROPIC_MODEL=claude-haiku-4-5-20251001
ANTHROPIC_TEMPERATURE=0.0

PII_SALT=change_me_now
```

---

## 8. Run

### Docker Compose

```bash
docker-compose up -d
```

### Local

```bash
uv run uvicorn collector_service.main:app --host 0.0.0.0 --port 8000
```

