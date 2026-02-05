Ось **єдиний, зведений та узгоджений `README.md`**, готовий до використання **як інструкція розгортання + сервісна документація + API usage**.
Формат — **чистий Markdown**, без припущень поза кодом, із чітким *happy path*.

Можеш **копіювати 1:1 у `README.md`**.

---


# 📘 External API Connector

Unified REST API connector for collecting and normalizing data from social platforms  
(**YouTube, Facebook, Instagram**) with a **single, consistent JSON response schema**.



## ✅ Purpose

This service solves the problem of integrating multiple social APIs with different
authentication methods, data formats, and error handling approaches.

**Result:**  
Clients work with **one REST API** and **one response schema**, regardless of data source.


## 📘 Table of Contents

1. [Architecture Overview](#-architecture-overview)
2. [Requirements](#-requirements)
3. [Project Structure](#project-structure)
4. [Quick Start (Local, 10 minutes)](#quick-start-local-10-minutes)
5. [Run as a Service (Docker)](#run-as-a-service-docker)
6. [Configuration (.env)](#configuration-env)
7. [API Usage (curl examples)](#api-usage-curl-examples)
8. [API Documentation](#api-documentation)
9. [Testing](#testing)
10. [Development: Adding a New Platform](#development-adding-a-new-platform)
11. [Troubleshooting](#troubleshooting)
12. [Roadmap](#roadmap)
13. [License](#license)
14. [Authors](#authors)

## 1. Architecture Overview

### Without External API Connector



Frontend ──┬──> YouTube API (Google schema)
├──> Facebook API (RapidAPI schema)
└──> Instagram API (different schema)

```

- Multiple integrations
- Different response formats
- Duplicated error handling
- Hard to scale and maintain

### With External API Connector

```

Client ──> External API Connector ──┬──> YouTube
├──> Facebook
└──> Instagram

```

- Single REST API
- Unified JSON schema
- Centralized validation and error handling
- Easy to extend

---

## 2. Requirements

### Local development
- Python **>= 3.11**
- `uv` (recommended) or `pip`
- API keys:
  - YouTube Data API v3
  - RapidAPI (Facebook / Instagram)

### Docker
- Docker **>= 20.10**

Optional:
- `make` (for convenience commands)

---

## 3. Project Structure

```

external_API_connector/
├── src/
│   └── external_api_connector/
│       ├── **init**.py
│       ├── **main**.py              # python -m external_api_connector
│       ├── main.py                  # FastAPI application
│       ├── clients/
│       │   ├── base_client.py       # Abstract API client
│       │   ├── youtube_client.py
│       │   ├── facebook_client.py
│       │   └── instagram_client.py  # planned
│       └── routers/
│           ├── youtube.py
│           ├── facebook.py
│           └── instagram.py         # planned
│
├── test/
│   ├── test_main.py
│   ├── test_youtube_client.py
│   ├── test_facebook_client.py
│   └── conftest.py
│
├── .env.example
├── Dockerfile
├── Makefile
├── pyproject.toml
├── uv.lock
└── README.md

````

---

## 4. Quick Start (Local, 10 minutes)

### 4.1 Clone repository

```bash
git clone <repository-url>
cd external_API_connector
````

### 4.2 Install dependencies

```bash
uv pip install -e ".[dev]"
```

### 4.3 Configure environment variables

```bash
cp .env.example .env
```

Edit `.env`:

```env
YOUTUBE_API_KEY=your_youtube_api_key
RAPIDAPI_KEY=your_rapidapi_key
```

### 4.4 Run development server

```bash
make dev
```

Or directly:

```bash
uvicorn external_api_connector.main:app \
  --app-dir=src \
  --reload \
  --host 127.0.0.1 \
  --port 8000
```

### 4.5 Verify

```bash
curl http://localhost:8000/health
```

Open documentation:

* Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
* ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## 5. Run as a Service (Docker)

### 5.1 Build Docker image

```bash
docker build -t external-api-connector:latest .
```

### 5.2 Run container

```bash
docker run -d \
  --name api-connector \
  --env-file .env \
  -p 8000:8000 \
  --restart unless-stopped \
  external-api-connector:latest
```

### 5.3 Check status

```bash
curl http://localhost:8000/health
docker logs -f api-connector
```

Stop / remove:

```bash
docker stop api-connector
docker rm api-connector
```

---

## 6. Configuration (.env)

> ⚠️ Do NOT commit `.env` to Git.

Minimal required:

```env
YOUTUBE_API_KEY=...
RAPIDAPI_KEY=...
```

Optional server configuration:

```env
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=info
RELOAD=true
```

---

## 7. API Usage (curl examples)

### 7.1 Health check

```bash
curl http://localhost:8000/health
```

Example response:

```json
{
  "status": "healthy",
  "service": "external-api-connector",
  "version": "0.1.0",
  "configuration": {
    "youtube_configured": true,
    "facebook_configured": true
  }
}
```

---

### 7.2 YouTube – list comments

```bash
curl "http://localhost:8000/youtube/comments?video_id=dQw4w9WgXcQ&max_results=5&order=time"
```

---

### 7.3 Facebook – search posts

```bash
curl "http://localhost:8000/facebook/search/posts?query=test&max_results=5"
```

---

### 7.4 Facebook – post comments

```bash
curl "http://localhost:8000/facebook/posts/123456/comments?max_results=20"
```

---

## 8. API Documentation

Automatically generated by FastAPI:

* Swagger UI: `/docs`
* ReDoc: `/redoc`
* OpenAPI JSON: `/openapi.json`

---

## 9. Testing

Run all tests:

```bash
make test
```

Or directly:

```bash
PYTHONPATH=src pytest test/ -v
```

Coverage:

```bash
PYTHONPATH=src pytest test/ -v \
  --cov=external_api_connector \
  --cov-report=html
```

---

## 10. Development: Adding a New Platform

### Step 1 – Create client

```python
class NewPlatformClient(BaseAPIClient):
    async def fetch_items(self, query: str):
        data = await self._make_request("GET", "/search", params={"q": query})
        return self._transform(data)
```

### Step 2 – Normalize response

```python
return [{
    "id": self._safe_str(item.get("id")),
    "text": self._safe_str(item.get("text")),
    "author": self._safe_str(item.get("author")),
    "created_time": self._safe_str(item.get("created_time")),
    "like_count": self._safe_int(item.get("likes"))
}]
```

### Step 3 – Register router in `main.py`

```python
app.include_router(
    new_platform.router,
    prefix="/new_platform",
    tags=["New Platform"]
)
```

➡ Frontend changes are **not required**.

---

## 11. Troubleshooting

### Module not found

```bash
export PYTHONPATH=src
uv pip install -e .
```

### YouTube API – 403 error

* Check quota in Google Cloud Console
* Reduce requests or add caching

### RapidAPI – 429 error

* Free tier limit reached
* Upgrade plan or implement caching

### Docker fails on startup

* Check `.env`
* Inspect logs: `docker logs api-connector`

---

## 12. Roadmap

* [ ] Instagram integration
* [ ] Redis caching layer
* [ ] Rate limiting middleware
* [ ] Analytics endpoints
* [ ] Background jobs

---

## 13. License

MIT License

---

## 14. Authors

* **Feliks Kostukevych** — [felkost@ukr.net](mailto:felkost@ukr.net)


