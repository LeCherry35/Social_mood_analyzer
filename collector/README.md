# Collector Service

Microservice for collecting, validating, processing and anonymizing comments from social media. Currently supports YouTube as a data source. Part of the **Social Mood Analyzer** project.

## Architecture

```
POST /collect
      |
      v
+------------------+     +-------------------+     +---------------------+
| 1. YouTube       | --> | 2. Anthropic LLM  | --> | 3. YouTube Comments |
|    Search API    |     |    Validation     |     |    API (threads +   |
|    (find videos) |     |    (relevance     |     |     replies)        |
|                  |     |     scoring)      |     |                     |
+------------------+     +-------------------+     +---------------------+
                                                            |
                                                            v
                                                   +---------------------+
                                                   | 4. Processing       |
                                                   |    Pipeline:        |
                                                   |    Normalize        |
                                                   |    Anonymize (PII)  |
                                                   |    Resonance score  |
                                                   |    Chunking         |
                                                   +---------------------+
                                                            |
                                                            v
                                                   +---------------------+
                                                   | 5. RabbitMQ         |
                                                   |    comments.chunks.q|
                                                   +---------------------+
```

### Pipeline steps

| Step | Description |
|------|-------------|
| **Search** | Find videos on YouTube by query within `date_from..date_to` interval |
| **Validate** | Anthropic Claude scores each video for relevance (0.0-1.0), filters by threshold |
| **Extract** | Fetch comments and replies from relevant videos (with pagination) |
| **Normalize** | Clean text (NFKC, control chars), ensure UTC timezone, validate counters |
| **Anonymize** | SHA256 hash author names with salt, strip PII (emails, URLs, phones, @handles) |
| **Resonance** | Compute engagement metric: `log1p(reactions) + 0.5 * log1p(replies)` |
| **Chunking** | Group comments by `(source, item_id)`, split into chunks (200-20000 bytes) |
| **Publish** | Send chunks to RabbitMQ with persistent delivery |

## Quick start

### Prerequisites

- Docker & Docker Compose
- YouTube Data API v3 key
- Anthropic API key

### 1. Configure environment

Create `collector/.env`:

```env
YOUTUBE_API_KEY=your_youtube_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key
PII_SALT=random_secret_string

RABBITMQ_URL=amqp://guest:guest@rabbitmq:5672/
```

### 2. Run with Docker Compose

```bash
# From the project root (Social_mood_analyzer/)
docker compose up -d
```

This starts:
- **RabbitMQ** (ports 5672, 15672 for management UI)
- **MongoDB** (port 27017)
- **Collector** (port 8000)

### 3. Verify

```bash
# Health check
curl http://localhost:8000/health

# RabbitMQ management UI
# http://localhost:15672 (guest/guest)
```

### Local development (without Docker)

```bash
cd collector
uv sync
uv run uvicorn collector_service.main:app --host 0.0.0.0 --port 8000 --reload
```

## API

### POST /collect

Collect and process comments from YouTube videos.

#### Request

```json
{
  "query": "machine learning tutorials",
  "date_from": "2026-01-25",
  "date_to": "2026-02-01",
  "top_k": 5,
  "sources": ["youtube"],
  "threshold": 0.6,
  "chunk_size": 2000,
  "max_total_comments": 500
}
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `query` | string | *required* | Search query |
| `date_from` | string | today - 7d | Start of search interval (YYYY-MM-DD) |
| `date_to` | string | today | End of search interval (YYYY-MM-DD) |
| `top_k` | int (1-50) | 10 | Max videos to search |
| `sources` | list | ["youtube"] | Data sources |
| `threshold` | float (0.0-1.0) | 0.6 | Relevance threshold for LLM validation |
| `chunk_size` | int (200-20000) | 2000 | Max chunk size in bytes |
| `max_total_comments` | int (1-5000) | 500 | Total comments limit |

#### Response

```json
{
  "batch_id": "c974c718-5c92-46d9-9560-0dca9f2e2eca",
  "items_found": 5,
  "items_relevant": 3,
  "comments_extracted": 42,
  "chunks_published": 4
}
```

### Example requests

**Minimal** (defaults: last 7 days, top 10 videos):

```bash
curl -X POST http://localhost:8000/collect \
  -H "Content-Type: application/json" \
  -d '{"query": "AI safety"}'
```

**Specific date range:**

```bash
curl -X POST http://localhost:8000/collect \
  -H "Content-Type: application/json" \
  -d '{
    "query": "machine learning tutorials",
    "date_from": "2026-01-01",
    "date_to": "2026-02-01",
    "top_k": 5,
    "threshold": 0.5,
    "max_total_comments": 20
  }'
```

**Strict relevance filter:**

```bash
curl -X POST http://localhost:8000/collect \
  -H "Content-Type: application/json" \
  -d '{
    "query": "climate change discussion",
    "date_from": "2026-01-15",
    "date_to": "2026-02-08",
    "top_k": 20,
    "threshold": 0.8,
    "chunk_size": 5000,
    "max_total_comments": 1000
  }'
```

## Queue message format

Messages are published to RabbitMQ queue `comments.chunks.q` as persistent JSON.

### RabbitMQ topology

| Parameter | Value |
|-----------|-------|
| Exchange | `comments.exchange` (DIRECT, durable) |
| Queue | `comments.chunks.q` (durable) |
| Dead Letter Exchange | `comments.dlx` |
| Dead Letter Queue | `comments.chunks.dlq` |
| Content-Type | `application/json` |
| Delivery Mode | PERSISTENT |

### ChunkMessage structure

```json
{
  "chunk_id": "04c46dde-149c-429e-be5b-d552012f8417",
  "source": "youtube",
  "time_gap": "2026-01-25..2026-02-01",
  "request": "machine learning tutorials",
  "comments": [
    {
      "metadata": {
        "item_id": "dQw4w9WgXcQ",
        "link": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "timestamp": "2026-02-01T10:30:00Z",
        "type": "comment",
        "comment_id": "UgxKREWq9fA...",
        "parent_id": null
      },
      "content": {
        "text": "Great video! [link]",
        "author": "a3f5b8c9d2e1...",
        "likes": 42,
        "reactions": 42,
        "replies": 3,
        "resonance": 3.892
      }
    }
  ]
}
```

### Field descriptions

**Chunk envelope:**

| Field | Description |
|-------|-------------|
| `chunk_id` | UUID of this chunk |
| `source` | Data source (`"youtube"`) |
| `time_gap` | Search date range (`"YYYY-MM-DD..YYYY-MM-DD"`) |
| `request` | Original search query |

**comment.metadata** (identification):

| Field | Description |
|-------|-------------|
| `item_id` | Video ID |
| `link` | Full YouTube video URL |
| `timestamp` | Comment creation time (ISO 8601 UTC) |
| `type` | `"comment"` (to video) or `"reply"` (to another comment) |
| `comment_id` | Unique comment ID |
| `parent_id` | Parent comment ID (`null` for top-level comments) |

**comment.content** (data):

| Field | Description |
|-------|-------------|
| `text` | Comment text with PII removed (`[email]`, `[link]`, `[phone]`, `[handle]`) |
| `author` | SHA256 hash of author name (anonymized) |
| `likes` | Like count |
| `reactions` | Reaction count |
| `replies` | Reply count |
| `resonance` | Engagement metric: `log1p(reactions) + 0.5 * log1p(replies)` |

## Configuration

All settings via environment variables or `.env` file:

```env
# App
APP_ENV=local
LOG_LEVEL=INFO

# RabbitMQ
RABBITMQ_URL=amqp://guest:guest@rabbitmq:5672/
RABBITMQ_EXCHANGE=comments.exchange
RABBITMQ_QUEUE=comments.chunks.q

# YouTube
YOUTUBE_API_KEY=your_key
YOUTUBE_TIMEOUT_SEC=10

# Anthropic
ANTHROPIC_API_KEY=your_key
ANTHROPIC_MODEL=claude-sonnet-4-0
ANTHROPIC_TEMPERATURE=0.0

# Security
PII_SALT=change_me_in_production

# Resilience
RETRY_MAX_ATTEMPTS=3
RETRY_BACKOFF_BASE_MS=300
RETRY_BACKOFF_MAX_MS=4000
```

## Tests

```bash
cd collector
uv run pytest tests/unit/ -v
```
