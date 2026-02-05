# 📘 External API Connector

Уніфікований API-конектор для зовнішніх соціальних платформ (YouTube, Instagram, TikTok)

## 📋 Зміст

- [Технологічний стек](#технологічний-стек)
- [Структура проєкту](#структура-проєкту)
- [Швидкий старт](#швидкий-старт)
- [Встановлення](#встановлення)
- [Налаштування](#налаштування)
- [Запуск](#запуск)
  - [Локальний запуск для розробки](#1-локальний-запуск-для-розробки)
  - [Запуск через Python модуль](#2-запуск-через-python-модуль)
  - [Запуск у Docker](#3-запуск-у-docker)
- [Тестування](#тестування)
  - [Unit тести (pytest)](#1-unit-тести-pytest)
  - [Тестування через Postman](#2-тестування-через-postman)
- [API документація](#api-документація)
- [Health Check Endpoints](#health-check-endpoints)
- [Розробка](#-розробка)
- [Ліцензія](#-ліцензія)

---

## 🛠 Технологічний стек

| Компонент | Технологія | Версія |
|-----------|-----------|--------|
| Backend Framework | FastAPI | ≥0.115.0 |
| ASGI Server | Uvicorn | ≥0.34.0 |
| HTTP Client | httpx | ≥0.28.0 |
| Environment Manager | python-dotenv | ≥1.0.0 |
| Package Manager | uv | latest |
| Testing | pytest | ≥8.3.0 |
| Containerization | Docker | ≥20.10 |
| Python | CPython | ≥3.11 |

---

## 📁 Структура проєкту

```
external_API_connector/
├── src/
│   └── external_api_connector/
│       ├── __init__.py              # Ініціалізація пакету
│       ├── __main__.py              # CLI entrypoint
│       ├── main.py                  # FastAPI додаток
│       ├── client.py                # YouTube API клієнт
│       └── routers/                 # API роутери
│           └── youtube.py
├── test/
│   └── test_main.py                 # Unit тести
├── .env                             # Змінні оточення (не комітити!)
├── .env.example                     # Приклад конфігурації
├── .dockerignore                    # Виключення для Docker
├── Dockerfile                       # Docker образ
├── Makefile                         # Автоматизація команд
├── pyproject.toml                   # Конфігурація проєкту
├── uv.lock                          # Lock файл залежностей
└── README.md                        # Ця документація
```

---

## Швидкий старт

```bash
# Клонування репозиторію
git clone <repository-url>
cd external_API_connector

# Встановлення залежностей
uv pip install -e ".[dev]"

# Налаштування змінних оточення
cp .env.example .env
# Відредагуйте .env та додайте ваш YOUTUBE_API_KEY

# Запуск сервера
make dev

# Перевірка роботи
curl http://localhost:8000/health
```

---

## 📦 Встановлення

### Передумови

- **Python** ≥3.11
- **uv** (менеджер пакетів)
- **Docker** (опціонально, для контейнеризації)
- **Make** (опціонально, для автоматизації)

### Крок 1: Встановлення uv

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Або через pip
pip install uv
```

### Крок 2: Створення віртуального середовища (опціонально)

```bash
# Створення venv
python -m venv .venv

# Активація (Linux/Mac)
source .venv/bin/activate

# Активація (Windows)
.venv\Scripts\activate
```

### Крок 3: Встановлення залежностей

```bash
# Встановлення основних залежностей
uv pip install -e .

# Встановлення з dev-залежностями (для розробки та тестування)
uv pip install -e ".[dev]"
```

### Крок 4: Оновлення залежностей

```bash
# Оновлення всіх пакетів до останніх версій
uv pip install --upgrade -e ".[dev]"

# Регенерація lock-файлу
uv pip compile pyproject.toml
```

---

## ⚙️ Налаштування

### Створення `.env` файлу

```bash
cp .env.example .env
```

### Редагування `.env`

```env
# YouTube API Configuration
YOUTUBE_API_KEY=AIzaSyD_YOUR_ACTUAL_API_KEY_HERE
YOUTUBE_VIDEO_ID=dQw4w9WgXcQ

# Server Configuration (опціонально)
HOST=0.0.0.0
PORT=8000
RELOAD=true
LOG_LEVEL=info
```

---

## ▶️ Запуск

### 1. Локальний запуск для розробки

#### Варіант A: Через Makefile (рекомендовано)

```bash
make dev
```

#### Варіант B: Через uvicorn напряму

```bash
uvicorn external_api_connector.main:app \
    --app-dir=src \
    --reload \
    --host 127.0.0.1 \
    --port 8000
```

#### Варіант C: З кастомними параметрами

```bash
uvicorn external_api_connector.main:app \
    --app-dir=src \
    --reload \
    --host 0.0.0.0 \
    --port 8080 \
    --log-level debug
```


### 2. Запуск через Python модуль

```bash
# Встановіть PYTHONPATH
export PYTHONPATH=src  # Linux/Mac
set PYTHONPATH=src     # Windows

# Запустіть модуль
python -m external_api_connector
```

**Або через встановлений CLI скрипт:**

```bash
# Після uv pip install -e .
api-server
```

---

### 3. Запуск у Docker

#### Крок 1: Збірка Docker образу

```bash
# Варіант A: Через Makefile
make docker-build

# Варіант B: Напряму
docker build -t external-api-connector:latest .

# Варіант C: З кастомним тегом
docker build -t external-api-connector:v0.1.0 .
```

#### Крок 2: Запуск контейнера

```bash
# Варіант A: Через Makefile (detached режим)
make docker-run

# Варіант B: Інтерактивний режим з логами
docker run --rm \
    --name api-connector \
    --env-file .env \
    -p 8000:8000 \
    external-api-connector:latest

# Варіант C: Detached режим з auto-restart
docker run -d \
    --name api-connector \
    --env-file .env \
    -p 8000:8000 \
    --restart unless-stopped \
    external-api-connector:latest
```

#### Крок 3: Перевірка статусу контейнера

```bash
# Список запущених контейнерів
docker ps

# Детальна інформація
docker inspect api-connector

# Перегляд логів
docker logs api-connector

# Стрімінг логів в реальному часі
docker logs -f api-connector

# Перевірка health check статусу
docker inspect api-connector | grep -A 10 Health
```

#### Крок 4: Зупинка та видалення

```bash
# Варіант A: Через Makefile
make docker-stop

# Варіант B: Напряму
docker stop api-connector
docker rm api-connector

# Варіант C: Форсована зупинка
docker kill api-connector
docker rm api-connector
```

#### Крок 5: Підключення до контейнера (debugging)

```bash
# Відкрити bash всередині контейнера
docker exec -it api-connector /bin/bash

# Виконати команду
docker exec api-connector curl http://localhost:8000/health
```

---

## Тестування

### 1. Unit тести (pytest)

#### Запуск всіх тестів

```bash
# Варіант A: Через Makefile
make test

# Варіант B: Напряму
PYTHONPATH=src pytest test/ -v

# Варіант C: З покриттям коду
PYTHONPATH=src pytest test/ -v --cov=external_api_connector --cov-report=html
```

#### Запуск конкретного тесту

```bash
PYTHONPATH=src pytest test/test_main.py::test_health_check -v
```

#### Запуск з детальним виводом

```bash
PYTHONPATH=src pytest test/ -vv -s
```

#### Перегляд покриття коду

```bash
# Після запуску з --cov-report=html
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
start htmlcov/index.html  # Windows
```

---

### 2. Тестування через Postman

#### Імпорт колекції

1. Створіть нову колекцію "External API Connector"
2. Додайте змінну оточення `BASE_URL = http://localhost:8000`

#### Тест 1: Health Check

**Request:**
```
GET {{BASE_URL}}/health
```

**Expected Response (200):**
```json
{
  "status": "healthy",
  "service": "external-api-connector"
}
```

**Postman Test Script:**
```javascript
pm.test("Status code is 200", () => {
    pm.response.to.have.status(200);
});

const data = pm.response.json();

pm.test("Response is an array", () => {
    pm.expect(data).to.be.an("array");
});

pm.test("Items count <= max_results", () => {
    const max = parseInt(pm.request.url.query.get("max_results") || "10", 10);
    pm.expect(data.length).to.be.at.most(max);
});
```

---

#### Тест 2: Отримання коментарів (успішний випадок)

**Request:**
```
GET {{BASE_URL}}/youtube/comments?video_id=dQw4w9WgXcQ&max_results=5
```

**Expected Response (200):**
```json
[
  {
    "id": "UgwL...",
    "author": "User Name",
    "channelId": "UC...",
    "profileImage": "https://...",
    "text": "Great video!",
    "likes": 42,
    "publishedAt": "2024-01-15T10:30:00Z",
    "updatedAt": "2024-01-15T10:30:00Z",
    "totalReplies": 3,
    "canReply": true,
    "isPublic": true
  }
]
```

**Postman Test Script:**
```javascript
pm.test("Each comment has required top-level fields", () => {
    if (data.length === 0) {
        console.log("⚠️ No comments returned");
        return;
    }

    const comment = data[0];
    
    // Top-Level Resource Fields
    pm.expect(comment).to.have.property("kind").that.is.a("string");
    pm.expect(comment).to.have.property("etag").that.is.a("string");
    pm.expect(comment).to.have.property("id").that.is.a("string");
    
    // Basic Information
    pm.expect(comment).to.have.property("authorDisplayName").that.is.a("string");
    pm.expect(comment).to.have.property("authorProfileImageUrl").that.is.a("string");
    pm.expect(comment).to.have.property("authorChannelUrl").that.is.a("string");
    pm.expect(comment).to.have.property("authorChannelId").that.is.a("string");
    pm.expect(comment).to.have.property("channelId").that.is.a("string");
    pm.expect(comment).to.have.property("videoId").that.is.a("string");
    
    // Comment Content
    pm.expect(comment).to.have.property("textDisplay").that.is.a("string");
    pm.expect(comment).to.have.property("textOriginal").that.is.a("string");
    
    // Engagement & Status
    pm.expect(comment).to.have.property("likeCount").that.is.a("number");
    pm.expect(comment).to.have.property("viewerRating").that.is.a("string");
    
    // Timestamps
    pm.expect(comment).to.have.property("publishedAt").that.is.a("string");
    pm.expect(comment).to.have.property("updatedAt").that.is.a("string");
    
    // Thread Information
    pm.expect(comment).to.have.property("canReply").that.is.a("boolean");
    pm.expect(comment).to.have.property("totalReplyCount").that.is.a("number");
    pm.expect(comment).to.have.property("isPublic").that.is.a("boolean");
    
    // Replies
    pm.expect(comment).to.have.property("replies").that.is.an("array");
});

// ========== Перевірка replies (якщо є) ==========

pm.test("Replies have correct structure", () => {
    if (data.length === 0) return;
    
    const commentWithReplies = data.find(c => c.replies && c.replies.length > 0);
    
    if (!commentWithReplies) {
        console.log("ℹ️ No comments with replies found");
        return;
    }
    
    const reply = commentWithReplies.replies[0];
    
    pm.expect(reply).to.have.property("kind").that.is.a("string");
    pm.expect(reply).to.have.property("id").that.is.a("string");
    pm.expect(reply).to.have.property("authorDisplayName").that.is.a("string");
    pm.expect(reply).to.have.property("textOriginal").that.is.a("string");
    pm.expect(reply).to.have.property("parentId").that.is.a("string");
    pm.expect(reply).to.have.property("likeCount").that.is.a("number");
});

// ========== Перевірка валідності даних ==========

pm.test("Comment data is valid", () => {
    if (data.length === 0) return;
    
    const comment = data[0];
    
    // Перевірка URL-ів
    pm.expect(comment.authorProfileImageUrl).to.match(/^https?:\/\//);
    pm.expect(comment.authorChannelUrl).to.match(/^https?:\/\//);
    
    // Перевірка timestamp format (ISO 8601)
    pm.expect(comment.publishedAt).to.match(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/);
    
    // Перевірка likeCount >= 0
    pm.expect(comment.likeCount).to.be.at.least(0);
    
    // Перевірка viewerRating values
    pm.expect(["none", "like", "dislike"]).to.include(comment.viewerRating);
});

// ========== Збереження даних в environment ==========

if (Array.isArray(data) && data.length > 0) {
    pm.environment.set("YOUTUBE_CHANNEL_ID", data[0].channelId);
    pm.environment.set("YOUTUBE_VIDEO_ID", data[0].videoId);
    pm.environment.set("FIRST_COMMENT_ID", data[0].id);
    
    console.log(`Saved channelId: ${data[0].channelId}`);
    console.log(`Saved videoId: ${data[0].videoId}`);
    console.log(`Saved commentId: ${data[0].id}`);
}

// ========== Статистика ==========

pm.test("Statistics", () => {
    const totalComments = data.length;
    const commentsWithReplies = data.filter(c => c.totalReplyCount > 0).length;
    const totalReplies = data.reduce((sum, c) => sum + (c.replies?.length || 0), 0);
    const totalLikes = data.reduce((sum, c) => sum + c.likeCount, 0);
    
    console.log(`Total comments: ${totalComments}`);
    console.log(`Comments with replies: ${commentsWithReplies}`);
    console.log(`Total replies loaded: ${totalReplies}`);
    console.log(`Total likes: ${totalLikes}`);
    
    pm.expect(totalComments).to.be.greaterThan(0);
});
```

---

#### Тест 3: Валідація (відсутній video_id)

**Request:**
```
GET {{BASE_URL}}/youtube/comments
```

**Expected Response (400):**
```json
{
  "detail": "video_id is required"
}
```

**Postman Test Script:**
```javascript
pm.test("Status code is 400", function () {
    pm.response.to.have.status(400);
});

pm.test("Error message is correct", function () {
    var jsonData = pm.response.json();
    pm.expect(jsonData.detail).to.include("video_id is required");
});
```

---

#### Тест 4: Валідація (некоректний max_results)

**Request:**
```
GET {{BASE_URL}}/youtube/comments?video_id=test&max_results=-5
```

**Expected Response (422):**
```json
{
  "detail": [
    {
      "type": "greater_than_equal",
      "loc": ["query", "max_results"],
      "msg": "Input should be greater than or equal to 1",
      "input": "-5"
    }
  ]
}
```

## API документація

### Автоматична документація

FastAPI автоматично генерує інтерактивну документацію:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **OpenAPI Schema:** http://localhost:8000/openapi.json

### Endpoints

#### `GET /health`

Перевірка стану сервісу.

**Response (200):**
```json
{
  "status": "healthy",
  "service": "external-api-connector"
}
```

---

#### `GET /youtube/comments`

Отримати коментарі з YouTube відео.

```
GET {{BASE_URL}}/youtube/comments?video_id={{YOUTUBE_VIDEO_ID}}&max_results=3&order=time
```

### Структура відповіді коментаря

Кожен коментар містить наступні поля:

#### Top-Level Resource Fields
- `kind` - Тип ресурсу ("youtube#commentThread")
- `etag` - ETag ресурсу
- `id` - Унікальний ID коментаря

#### Basic Information
- `authorDisplayName` - Ім'я автора
- `authorProfileImageUrl` - URL аватара автора
- `authorChannelUrl` - URL каналу автора
- `authorChannelId` - ID каналу автора
- `channelId` - ID каналу, де знаходиться коментар
- `videoId` - ID відео

#### Comment Content
- `textDisplay` - Текст коментаря (HTML або plain text)
- `textOriginal` - Оригінальний текст від користувача

#### Engagement & Status
- `likeCount` - Кількість лайків
- `viewerRating` - Оцінка поточного користувача (like/none/dislike)
- `moderationStatus` - Статус модерації (published/heldForReview/likelySpam/rejected)

#### Timestamps
- `publishedAt` - Дата публікації (ISO 8601)
- `updatedAt` - Дата останнього оновлення (ISO 8601)

#### Thread Information (тільки для top-level коментарів)
- `canReply` - Чи можна відповідати на коментар
- `totalReplyCount` - Загальна кількість відповідей
- `isPublic` - Чи є коментар публічним

#### Reply Information
- `parentId` - ID батьківського коментаря (для відповідей)
- `replies` - Масив відповідей на коментар

---
## Health Check Endpoints

API надає два health check endpoints:

#### `/health` - Детальний статус

Повертає повну інформацію про стан сервісу:
- Статус сервісу (`healthy` | `degraded` | `unhealthy`)
- Версію
- Timestamp
- Конфігурацію (чи налаштований YouTube API)
- Статус залежностей (доступність YouTube API)
```bash
curl http://localhost:8000/health
```

## 👨‍💻 Розробка

### Структура коду

#### Додавання нового API endpoint

1. Створіть роутер у `src/external_api_connector/routers/`
2. Зареєструйте роутер у `main.py`:

```python
from external_api_connector.routers import instagram

app.include_router(instagram.router, prefix="/instagram", tags=["Instagram"])
```

#### Додавання нового клієнта

Створіть файл `src/external_api_connector/clients/instagram_client.py`:

```python
import httpx
from typing import List, Dict

async def fetch_instagram_posts(user_id: str) -> List[Dict]:
    """Отримати пости з Instagram"""
    # Ваша логіка
    pass
```

---

### Лінтинг та форматування

```bash
# Встановіть ruff
uv pip install ruff

# Перевірка коду
make lint
# або
ruff check src/

# Автоформатування
make format
# або
ruff format src/
```

---

### Очистка кешу

```bash
# Варіант A: Через Makefile
make clean

# Варіант B: Напряму
find . -type d -name "__pycache__" -exec rm -rf {} +
find . -type f -name "*.pyc" -delete
```

---

### Оновлення залежностей

```bash
# Оновити всі пакети
uv pip install --upgrade -e ".[dev]"

# Регенерувати lock-файл
uv pip compile pyproject.toml

# Перевірити застарілі пакети
uv pip list --outdated
```

---

## 📄 Ліцензія

MIT License

---

## Автори

- **Feliks Kostukevych** - [felkost@ukr.net](mailto:felkost@ukr.net)

---
