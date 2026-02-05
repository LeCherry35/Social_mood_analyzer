# Development Setup Guide

This guide explains how to run the application in different development modes.

## Quick Start Options

### Option 1: Full Local Development (Recommended for Development)

Run only MongoDB and RabbitMQ in Docker, everything else locally:

```bash
# 1. Start only infrastructure services
docker compose up mongo rabbitmq

# 2. In separate terminals, run each service:

# Terminal 1 - Node API
cd node-api
npm install
npm run dev

# Terminal 2 - Frontend
cd frontend
npm install
npm run dev

# Terminal 3 - Agent (Python)
cd agent
pip install -r requirements.txt
uvicorn src.main:app --reload --port 8000
```

**Access:**
- Frontend: http://localhost:5173 (Vite dev server)
- API: http://localhost:3001
- Agent: http://localhost:8000

### Option 2: Hybrid Mode

Run some services in Docker, others locally:

```bash
# Start infrastructure + backend services
docker compose up mongo rabbitmq node-api agent

# Run frontend locally for hot reload
cd frontend
npm run dev
```

### Option 3: Full Docker (Production-like)

Everything in Docker:

```bash
# Start all services
docker compose up --build

# Access at http://localhost:3000
```

## Switching Between Modes

### For docker-compose.yml:

To run services locally, simply comment them out:

```yaml
services:
  mongo:
    # ... always keep this running

  rabbitmq:
    # ... always keep this running

  # Comment out to run locally:
  # node-api:
  #   build: ./node-api
  #   ...

  # Comment out to run locally:
  # frontend:
  #   build: ./frontend
  #   ...

  # Comment out to run locally:
  # agent:
  #   build: ./agent
  #   ...
```

### Environment Variables:

**node-api/.env** (already configured for local dev):
```env
PORT=3001
MONGODB_URI=mongodb://root:imnotthepassword@localhost:27017/social_mood_analyzer?authSource=admin
RABBITMQ_URI=amqp://localhost:5672
NODE_ENV=development
```

**frontend/.env** (toggle based on mode):
```env
# For local dev (frontend on 5173, API on 3001)
VITE_API_URL=http://localhost:3001

# For production/Docker (nginx reverse proxy)
# VITE_API_URL=/api
```

**frontend/.env.development** (Vite automatically uses this in dev mode):
```env
VITE_API_URL=http://localhost:3001
```

**frontend/.env.production** (Vite automatically uses this in production build):
```env
VITE_API_URL=/api
```

## Port Reference

| Service  | Local Dev | Docker (Internal) | Docker (External) |
|----------|-----------|-------------------|-------------------|
| Frontend | 5173      | 80                | 3000              |
| Node API | 3001      | 3001              | exposed via nginx |
| Agent    | 8000      | 8000              | internal only     |
| MongoDB  | 27017     | 27017             | 27017             |
| RabbitMQ | 5672      | 5672              | 5672              |
| RabbitMQ UI | 15672  | 15672             | 15672             |

## Common Development Workflows

### Working on Frontend Only

```bash
# Start infrastructure and backend
docker compose up mongo rabbitmq node-api agent -d

# Run frontend locally with hot reload
cd frontend
npm run dev
```

### Working on Backend API Only

```bash
# Start infrastructure and frontend
docker compose up mongo rabbitmq frontend -d

# Run API locally
cd node-api
npm run dev
```

### Working on Agent Only

```bash
# Start infrastructure and other services
docker compose up mongo rabbitmq node-api frontend -d

# Run agent locally
cd agent
uvicorn src.main:app --reload --port 8000
```

### Full Local Stack (Best for debugging)

```bash
# Start only infrastructure
docker compose up mongo rabbitmq -d

# Run all services locally in separate terminals
cd node-api && npm run dev
cd frontend && npm run dev
cd agent && uvicorn src.main:app --reload --port 8000
```

## Stopping Services

```bash
# Stop all Docker services
docker compose down

# Stop and remove volumes (clean slate)
docker compose down -v

# Stop specific services
docker compose stop frontend node-api
```

## Troubleshooting

### Port Already in Use

If you see "port already in use" errors:

```bash
# Check what's using the port (e.g., 3001)
lsof -ti:3001

# Kill the process
kill -9 $(lsof -ti:3001)
```

### Frontend Can't Connect to API

**If running locally:**
- Check `frontend/.env` has `VITE_API_URL=http://localhost:3001`
- Restart Vite dev server after changing env vars

**If running in Docker:**
- Check `frontend/.env.production` has `VITE_API_URL=/api`
- Rebuild frontend: `docker compose up --build frontend`

### MongoDB Connection Issues

Local development connects to `localhost:27017`, which works because Docker exposes the port.

If you see connection errors:
```bash
# Check if MongoDB container is running
docker compose ps mongo

# Check MongoDB logs
docker compose logs mongo
```

## Benefits of Each Mode

**Full Local:**
- ✅ Fastest hot reload
- ✅ Easy debugging with IDE
- ✅ No Docker build times
- ❌ Different environment from production

**Hybrid:**
- ✅ Mix of speed and production-like environment
- ✅ Test integration while developing

**Full Docker:**
- ✅ Exact production environment
- ✅ Easy to share/replicate
- ❌ Slower feedback loop
- ❌ Requires rebuilds for changes

## Recommended Setup

For daily development:
```bash
# Keep this running in background
docker compose up -d mongo rabbitmq

# Then run your service locally based on what you're working on
npm run dev  # in the service directory
```

Switch to full Docker mode when:
- Testing nginx routing
- Preparing for production
- Testing Docker builds
- Sharing environment with team
