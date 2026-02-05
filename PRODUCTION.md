# Production Setup with Nginx Reverse Proxy

This guide explains how to run the application in a production-like environment where nginx serves both the frontend and API on the same domain/port.

## Architecture

```
Browser (localhost:3000)
         |
         v
    Frontend Container (nginx:80)
         |
         ├─> /api/* → Node API Container (3001)
         └─> /*     → React Static Files
```

## How It Works

1. **Single Entry Point**: All requests go to `localhost:3000` (frontend container)
2. **Path-Based Routing**:
   - `/api/*` requests are proxied to the Node.js API backend
   - All other requests serve the React app (with client-side routing support)
3. **No CORS Issues**: Since everything is on the same domain/port, no CORS configuration needed in production

## Starting the Production Environment

```bash
# Build and start all services
docker-compose up --build

# Or run in detached mode
docker-compose up -d --build
```

## Accessing the Application

- **Frontend + API**: http://localhost:3000
- **Direct API** (internal only): http://node-api:3001
- **MongoDB**: localhost:27017
- **RabbitMQ Management**: http://localhost:15672 (guest/guest)

## API Endpoints

All API calls from the frontend use relative URLs with `/api` prefix:

```javascript
// Frontend automatically calls: http://localhost:3000/api/health
api.get('/health')

// nginx proxies to: http://node-api:3001/health
```

## Environment Variables

### Frontend (.env.production)
```
VITE_API_URL=/api
```

### Node API (docker-compose.yml)
```
PORT=3001
MONGODB_URI=mongodb://root:imnotthepassword@mongo:27017/social_mood_analyzer?authSource=admin
RABBITMQ_URI=amqp://rabbitmq:5672
NODE_ENV=production
```

## Stopping the Application

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (clean slate)
docker-compose down -v
```

## Viewing Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f frontend
docker-compose logs -f node-api
docker-compose logs -f agent
```

## Troubleshooting

### API requests failing with 502 Bad Gateway
- Check if node-api container is running: `docker-compose ps`
- Check node-api logs: `docker-compose logs node-api`
- Verify the API is responding: `docker-compose exec node-api curl http://localhost:3001/health`

### Frontend not loading
- Check frontend logs: `docker-compose logs frontend`
- Verify nginx configuration: `docker-compose exec frontend nginx -t`

### Database connection issues
- Ensure MongoDB is running: `docker-compose ps mongo`
- Check MongoDB logs: `docker-compose logs mongo`

## Network Configuration

All services are connected via the `app-network` bridge network, allowing them to communicate using container names as hostnames.

## Security Notes

For actual production deployment:
1. Change MongoDB credentials
2. Use proper secrets management
3. Add SSL/TLS certificates
4. Configure firewall rules
5. Set up proper logging and monitoring
6. Use production-grade environment variables
7. Add rate limiting in nginx
8. Enable nginx caching for static assets
