# 🐳 Docker Quick Reference Guide

## Production Commands

### Start Services
```bash
# Build and start all services
docker compose up --build

# Start in background (detached mode)
docker compose up -d --build

# Start without building
docker compose up -d
```

### Stop Services
```bash
# Stop services (keeps volumes)
docker compose down

# Stop and remove volumes (⚠️ deletes data)
docker compose down -v

# Stop and remove everything including images
docker compose down --rmi all -v
```

### View Logs
```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f backend
docker compose logs -f frontend
docker compose logs -f mongo

# Last 100 lines
docker compose logs --tail=100 backend
```

### Service Management
```bash
# Check status
docker compose ps

# Restart a service
docker compose restart backend

# Rebuild a specific service
docker compose build backend
docker compose up -d backend
```

## Development Commands

### Start Dev Environment
```bash
# With hot reload
docker compose -f docker-compose.dev.yml up --build

# In background
docker compose -f docker-compose.dev.yml up -d --build
```

### Stop Dev Environment
```bash
docker compose -f docker-compose.dev.yml down
```

## Container Access

### Execute Commands
```bash
# Backend shell
docker compose exec backend sh

# Frontend shell  
docker compose exec frontend sh

# MongoDB shell
docker compose exec mongo mongosh

# Run Python script in backend
docker compose exec backend python /app/scripts/seed.py
```

### Copy Files
```bash
# From container to host
docker compose cp backend:/app/logs ./logs

# From host to container
docker compose cp ./data backend:/app/data
```

## Database Operations

### Seed Database
```bash
docker compose exec backend python /app/scripts/seed.py
```

### Backup MongoDB
```bash
# Create backup
docker compose exec mongo mongodump --out=/data/backup

# Copy to host
docker compose cp mongo:/data/backup ./backup

# Compress
tar -czf backup-$(date +%Y%m%d).tar.gz backup/
```

### Restore MongoDB
```bash
# Copy to container
docker compose cp ./backup mongo:/data/backup

# Restore
docker compose exec mongo mongorestore /data/backup
```

### Access MongoDB
```bash
# MongoDB shell
docker compose exec mongo mongosh

# Then in mongosh:
use salon_booking
db.appointments.find()
db.services.find()
db.users.find()
```

## Debugging

### Check Container Health
```bash
# List all containers
docker ps -a

# Inspect a container
docker inspect salon_backend_prod

# Check healthcheck status
docker inspect --format='{{.State.Health.Status}}' salon_backend_prod
```

### Resource Usage
```bash
# All containers
docker stats

# Specific container
docker stats salon_backend_prod
```

### Network Debugging
```bash
# List networks
docker network ls

# Inspect network
docker network inspect salon_network

# Test connectivity between containers
docker compose exec backend ping mongo
```

### Clean Up

```bash
# Remove stopped containers
docker container prune

# Remove unused images
docker image prune

# Remove unused volumes
docker volume prune

# Remove everything unused
docker system prune -a --volumes
```

## Health Checks

### Backend Health
```bash
curl http://localhost:8000/api/health
# Expected: {"ok":true,"status":"healthy"}
```

### Frontend Health
```bash
curl http://localhost:5173/health
# Expected: healthy
```

### MongoDB Health
```bash
docker compose exec mongo mongosh --eval "db.runCommand('ping')"
```

## Troubleshooting

### Port Already in Use
```bash
# Find process using port
lsof -i :5173
lsof -i :8000

# Kill process
kill -9 <PID>
```

### Service Won't Start
```bash
# View logs
docker compose logs backend

# Check if port is available
netstat -tuln | grep 8000

# Restart service
docker compose restart backend
```

### Permission Issues
```bash
# Fix volume permissions (Linux)
sudo chown -R $USER:$USER .

# Run as root temporarily
docker compose exec -u root backend sh
```

### Network Issues
```bash
# Recreate network
docker compose down
docker network prune
docker compose up -d
```

## Environment Variables

### View Current Variables
```bash
# Backend
docker compose exec backend env | grep -E "(MONGO|JWT|STRIPE)"

# Frontend
docker compose exec frontend env | grep REACT_APP
```

### Override Variables
```bash
# Create .env file in project root
cat > .env << EOF
MONGO_URL=mongodb://mongo:27017
JWT_SECRET=my-custom-secret
EOF

# Docker Compose will automatically use it
docker compose up -d
```

## Performance

### Monitor Performance
```bash
# Real-time stats
docker stats

# Container logs size
docker compose logs --no-log-prefix backend | wc -l
```

### Optimize Build
```bash
# Build with no cache
docker compose build --no-cache

# Parallel build
docker compose build --parallel

# Pull base images first
docker compose pull
```

## Production Deployment

### Build for Production
```bash
# Build optimized images
docker compose build

# Tag for registry
docker tag salon_backend_prod myregistry/salon-backend:latest
docker tag salon_frontend_prod myregistry/salon-frontend:latest

# Push to registry
docker push myregistry/salon-backend:latest
docker push myregistry/salon-frontend:latest
```

### Update Production
```bash
# Pull latest images
docker compose pull

# Restart with new images
docker compose up -d

# Or rolling update (no downtime)
docker compose up -d --no-deps --build backend
```

## Useful Aliases

Add to your `~/.bashrc` or `~/.zshrc`:

```bash
# Docker Compose shortcuts
alias dc='docker compose'
alias dcu='docker compose up -d'
alias dcd='docker compose down'
alias dcl='docker compose logs -f'
alias dcp='docker compose ps'

# Salon specific
alias salon-start='docker compose up -d'
alias salon-stop='docker compose down'
alias salon-logs='docker compose logs -f'
alias salon-restart='docker compose restart'
alias salon-seed='docker compose exec backend python /app/scripts/seed.py'
```

## Quick Validation

Run the validation script:
```bash
./validate-docker.sh
```

This script will:
- ✅ Check Docker installation
- ✅ Verify all required files
- ✅ Build images
- ✅ Start services
- ✅ Test health endpoints
- ✅ Show service status
