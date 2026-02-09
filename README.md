# Social Mood Analyzer

Orchestrated Agentic System for Analyzing Public Discourse, Emotions, Stance, and Polarization regarding selected topic

---

## Overview

**Social Mood Analyzer** is a distributed, analytical agentic system designed to process large volumes of public discussions (YouTube, Reddit, Facebook, Instagram, etc.) and transform them into structured, business‑ready insights about selected topic/product.

At the current stage of implementation, data collection is carried out from YouTube. Currently, data collection is performed on request, but it is possible to implement cron launch.

The system collects raw public discourse, enriches it via specialized AI agents (topics, emotions, stance, polarization, competition, etc.), aggregates results, and exposes them through frontend dashboard.

The architecture is optimized for:
- High‑volume async ingestion
- Parallel agent execution
- Probabilistic social signal extraction
- Business and reputation analytics

---

## High‑Level Architecture

**Data Flow:**

1. **Collector** pull data from social platforms
2. Raw data is pushed to **RabbitMQ**
3. **Orchestrator** consumes messages and coordinates agents
4. **Agents (LLM‑powered)** analyze discourse in parallel
5. Results are aggregated and stored in **MongoDB**
6. **FastAPI** exposes analytics
7. **Frontend** visualizes insights

---

## Tech Stack

- **Python 3.11**
- **FastAPI** — collector, orchestrator & agents interface
- **RabbitMQ** — async message broker
- **MongoDB** — document storage
- **Docker / Docker Compose** — local orchestration
- **LLM providers** — Anthropic
- **Middleware** - Node.js
- **Frontend** — React (localhost:3000)

---

## Services

| Service      | Description                                                                     |
|--------------|---------------------------------------------------------------------------------|
| collector-*  | [Platform‑specific data collectors](collector/README.md)                        |
| rabbitmq     | Message broker                                                                  |
| orchestrator | Core coordinator & aggregator                                                   |
| agents       | [Topic, Emotion, Stance, Polarization, etc.](docs/agents_description/agents.md) |
| mongodb      | Persistent storage                                                              |
| middleware   | Node.js                                                                         |
| frontend     | [Analytics dashboard](frontend/README.md)                                       |

More information about the collector: [here](docs/collector_service_description.md)

---

## Quick Start

### 1. Build containers

Each service has an example `.env` for proper startup.

| .env.example                              |
|-------------------------------------------|
| [collector](collector/.env.example)       |
| [orchestrator](orchestrator/.env.example) |
| [agents](agents/.env.example)             |
| [node-api ](node-api/.env.example)        |
| [frontend](frontend/.env.example)         |

In provided zip archive all necessary .envs (including API keys) are present

```bash
docker compose -p social_mood_analyzer build --no-cache
```

### 2. Start system

```bash
docker compose -p social_mood_analyzer up -d
```

### 3. Stop system

```bash
docker compose -p social_mood_analyzer down
```

---

## Access Points

| Component   | URL |
|-------------|----|
| Frontend    | http://localhost:3000 |
| Middleware  | http://localhost:3000/api* |
| Agent API   | http://localhost:8000 |
| RabbitMQ UI | http://localhost:15672 |
| MongoDB     | mongodb://localhost:27017 |

RabbitMQ default credentials:
```
user: guest
password: guest
```

---

## Input Message Format

Messages consumed by the orchestrator from RabbitMQ:

```json
{
  "id": "660f9511-...",
  "source": "youtube",
  "time_gap": "2026-01-25..2026-02-01",
  "request": "original search query",
  "content": [
    {
      "metadata": {
        "item_id": "dQw4w9WgXcQ",
        "link": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "timestamp": "2026-02-01T10:30:00Z",
        "type": "comment",
        "comment_id": "UgxKREWq9fA...",
        "parent_id": null
      },
      "comment": {
        "text": "Чудове відео! [link]",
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

---

## Agents Overview

| Agent | Purpose |
|-----|--------|
| TopicAgent | Extracts topics & targets |
| GeoLanguageAgent | Language & country inference |
| ContextMoodAgent | Global mood & trust |
| EmotionAgent | Emotions & causes (per topic) |
| StanceAgent | Support / oppose / indifference |
| PolarizationAgent | Conflict & communication style |
| AffectiveDimensionsAgent | Valence‑Arousal‑Dominance |
| CompetitiveAgent | Competitor & churn analysis |

Agents are executed **in parallel** per topic.

---

## Orchestrator Logic (Simplified)

1. Consume message from RabbitMQ
2. Run TopicAgent, GeoLanguageAgent and ContextMoodAgent
3. For each topic:
   - Fan‑out to topic‑scoped agents
4. Aggregate results
5. Persist to MongoDB

---

Swagger of agent service UI available at:
```
http://localhost:8000/docs
```

---

## Frontend

Runs at:
```
http://localhost:3000
```

---

## Development Notes

- Agents are stateless
- All communication is JSON‑based
- Probabilistic outputs are normalized
- System is designed for horizontal scaling

---

## Roadmap

- Streaming temporal analysis
- Cross‑platform sentiment comparison
- Alerting & anomaly detection
- Export to BI tools

---
