# Social_mood_analyzer

A full-stack application with React frontend, Node.js backend, and Python FastAPI agent service, using MongoDB and RabbitMQ.

## Project Structure

```
Social_mood_analyzer/
├── node-api/          # Node.js + Express backend
│   ├── src/
│   │   ├── config/       # Configuration files (DB, etc.)
│   │   ├── routes/       # API routes
│   │   ├── middleware/   # Express middleware
│   │   └── index.js      # Application entry point
│   ├── .env              # Environment variables (not in git)
│   ├── .env.example      # Example environment variables
│   ├── package.json      # Backend dependencies
│   └── Dockerfile        # Backend Docker configuration
│
├── agent/             # Python + FastAPI agent service
│   ├── src/
│   │   ├── config/       # Configuration files (settings, etc.)
│   │   ├── routes/       # API routes
│   │   └── main.py       # Application entry point
│   ├── .env              # Environment variables (not in git)
│   ├── .env.example      # Example environment variables
│   ├── requirements.txt  # Python dependencies
│   └── Dockerfile        # Agent Docker configuration
│
├── frontend/     # React + Vite frontend
│   ├── src/
│   │   ├── services/     # API client services
│   │   ├── App.jsx       # Main app component
│   │   └── main.jsx      # Application entry point
│   ├── .env              # Environment variables (not in git)
│   ├── .env.example      # Example environment variables
│   ├── vite.config.js    # Vite configuration with proxy
│   ├── package.json      # Frontend dependencies
│   └── Dockerfile        # Frontend Docker configuration
│
├── docker-compose.yml    # Docker services configuration
├── .gitignore
└── README.md
```

## Port Assignments

- **3000** - React frontend (Vite dev server)
- **3001** - Node.js backend API
- **8000** - Python FastAPI agent service
- **27017** - MongoDB
- **5672** - RabbitMQ AMQP
- **15672** - RabbitMQ Management UI (http://localhost:15672, guest/guest)

## Prerequisites

- Node.js 20+ and npm
- Python 3.11+
- Docker and Docker Compose

## Development Setup

### 1. Start Docker Services

Start MongoDB and RabbitMQ in Docker:

```bash
docker compose up -d
```

Verify services are running:

```bash
docker compose ps
```

Access RabbitMQ Management UI: http://localhost:15672 (guest/guest)

### 2. Setup Backend API Service

Navigate to the backend directory and install dependencies:

```bash
cd node-api
npm install
```

Copy the example environment file and configure:

```bash
cp .env.example .env
```

Start the backend in development mode with hot reload:

```bash
npm run dev
```

Or start without hot reload:

```bash
npm start
```

The backend will be available at http://localhost:3001

Test the health endpoint:

```bash
curl http://localhost:3001/health
```

### 3. Setup Frontend Service

In a new terminal, navigate to the frontend directory:

```bash
cd frontend
npm install
```

Copy the example environment file:

```bash
cp .env.example .env
```

Start the frontend development server:

```bash
npm run dev
```

The frontend will be available at http://localhost:3000

### 4. Setup Agent Service

In a new terminal, navigate to the agent directory:

```bash
cd agent
```

Create a Python virtual environment:

```bash
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Copy the example environment file:

```bash
cp .env.example .env
```

Start the agent service:

```bash
uvicorn src.main:app --reload --port 8000
```

The agent service will be available at http://localhost:8000

Test the health endpoint:

```bash
curl http://localhost:8000/health
```

View API documentation at http://localhost:8000/docs

## Environment Variables

### Backend (`node-api/.env`)

```env
PORT=3001
MONGODB_URI=mongodb://root:imnotthepassword@localhost:27017/social_mood_analyzer?authSource=admin
RABBITMQ_URI=amqp://localhost:5672
NODE_ENV=development
FRONTEND_URL=http://localhost:3000
```

### Agent (`agent/.env`)

```env
PORT=8000
MONGODB_URI=mongodb://root:imnotthepassword@localhost:27017/social_mood_analyzer?authSource=admin
RABBITMQ_URI=amqp://localhost:5672
ENVIRONMENT=development
FRONTEND_URL=http://localhost:3000
```

### Frontend (`frontend/.env`)

```env
VITE_API_URL=/api
```

## API Endpoints

### Health Check

**Node.js Backend:**
- `GET /health` - Backend health status
- `GET /api/health` - API health status (same as above)

Returns:
```json
{
  "status": "ok",
  "timestamp": "2024-01-01T00:00:00.000Z",
  "uptime": 123.456,
  "environment": "development",
  "mongodb": "connected"
}
```

**Python Agent:**
- `GET /health` - Agent service health status

Returns:
```json
{
  "status": "ok",
  "timestamp": "2024-01-01T00:00:00.000Z",
  "uptime": 123.456,
  "environment": "development",
  "mongodb": "disconnected"
}
```

**API Documentation:**
- `GET /docs` - Swagger UI (agent service only)

## Development Workflow

### Backend Development

The backend uses `nodemon` for hot reload:

```bash
cd node-api
npm run dev
```

Any changes to files in `src/` will automatically restart the server.

### Frontend Development

The frontend uses Vite's hot module replacement:

```bash
cd frontend
npm run dev
```

Changes to React components will update instantly in the browser.

### Agent Development

The agent service uses uvicorn with `--reload` for hot reload:

```bash
cd agent
source venv/bin/activate
uvicorn src.main:app --reload --port 8000
```

Any changes to files in `src/` will automatically restart the server.

### API Proxy

The frontend is configured to proxy API requests to the backend:

- Frontend calls to `/api/*` are forwarded to `http://localhost:3001`
- This avoids CORS issues during development
- Configuration is in `frontend/vite.config.js`

## Docker Deployment (Optional)

The `docker-compose.yml` includes commented service definitions for running the entire stack in Docker.

To run services in Docker, uncomment the `node-api`, `agent`, and `frontend` sections in `docker-compose.yml` and run:

```bash
docker compose up --build
```

Or to run individual services:

```bash
# Run just the agent service
docker compose up agent --build

# Run backend and agent
docker compose up node-api agent --build
```

## Useful Commands

### Docker

```bash
# Start all services
docker compose up -d

# Stop all services
docker compose down

# View logs
docker compose logs -f

# Restart a service
docker compose restart mongo

# Remove all volumes (WARNING: deletes data)
docker compose down -v
```

### Backend

```bash
# Install dependencies
npm install

# Run in development mode
npm run dev

# Run in production mode
npm start
```

### Frontend

```bash
# Install dependencies
npm install

# Run development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

### Agent

```bash
# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run in development mode with hot reload
uvicorn src.main:app --reload --port 8000

# Run in production mode
uvicorn src.main:app --host 0.0.0.0 --port 8000
```

## Troubleshooting

### MongoDB Connection Issues

If you see "Authentication failed":

1. Make sure MongoDB is running: `docker compose ps`
2. Check the password in `.env` matches `docker-compose.yml`
3. Try restarting MongoDB: `docker compose restart mongo`

### Port Already in Use

If you see "EADDRINUSE" error:

```bash
# Find and kill process on port 3001 (backend)
lsof -ti:3001 | xargs kill -9

# Or for port 3000 (frontend)
lsof -ti:3000 | xargs kill -9
```

### Frontend Can't Connect to Backend

1. Make sure backend is running on port 3001
2. Check browser console for errors
3. Verify Vite proxy configuration in `vite.config.js`

## License

MIT
