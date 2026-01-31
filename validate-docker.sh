#!/bin/bash

# Docker Setup Validation Script for Salon Booking Platform

set -e

echo "🔍 Validating Docker Setup..."
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi
echo "✅ Docker is installed"

# Check if Docker Compose is installed
if ! command -v docker compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi
echo "✅ Docker Compose is installed"

# Check if required files exist
echo ""
echo "📁 Checking required files..."

required_files=(
    "docker-compose.yml"
    "docker-compose.dev.yml"
    "backend/Dockerfile"
    "backend/Dockerfile.dev"
    "frontend/Dockerfile"
    "frontend/Dockerfile.dev"
    "frontend/nginx.conf"
    "backend/.env.example"
    "frontend/.env.example"
)

for file in "${required_files[@]}"; do
    if [ -f "$file" ]; then
        echo "  ✅ $file"
    else
        echo "  ❌ $file (missing)"
        exit 1
    fi
done

echo ""
echo "🏗️  Building Docker images (this may take a few minutes)..."
echo ""

# Build production images
docker compose build --no-cache

echo ""
echo "✅ Docker images built successfully!"
echo ""
echo "🧪 Running health checks..."
echo ""

# Start services
docker compose up -d

# Wait for services to be healthy
echo "⏳ Waiting for services to start..."
sleep 10

# Check backend health
echo "🔍 Checking backend health..."
max_attempts=30
attempt=0
until curl -s http://localhost:8000/api/health > /dev/null 2>&1; do
    attempt=$((attempt + 1))
    if [ $attempt -eq $max_attempts ]; then
        echo "❌ Backend failed to start after $max_attempts attempts"
        echo ""
        echo "📋 Backend logs:"
        docker compose logs backend
        docker compose down
        exit 1
    fi
    echo "  Attempt $attempt/$max_attempts - waiting for backend..."
    sleep 2
done

health_response=$(curl -s http://localhost:8000/api/health)
echo "✅ Backend is healthy: $health_response"

# Check frontend
echo "🔍 Checking frontend..."
if curl -s http://localhost:5173 > /dev/null 2>&1; then
    echo "✅ Frontend is accessible"
else
    echo "⚠️  Frontend may not be ready yet (this is normal)"
fi

echo ""
echo "🎉 Docker setup validation complete!"
echo ""
echo "📊 Services status:"
docker compose ps
echo ""
echo "🔗 Access your application:"
echo "  - Frontend: http://localhost:5173"
echo "  - Backend: http://localhost:8000"
echo "  - API Docs: http://localhost:8000/docs"
echo "  - Health: http://localhost:8000/api/health"
echo ""
echo "🛑 To stop services:"
echo "  docker compose down"
echo ""
echo "📝 View logs:"
echo "  docker compose logs -f"
echo ""

# Ask user if they want to stop services
read -p "Do you want to stop the services now? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🛑 Stopping services..."
    docker compose down
    echo "✅ Services stopped"
else
    echo "✅ Services are still running"
fi
