#!/bin/bash

# Start Redis Server
echo "========================================"
echo "Starting Redis Server"
echo "========================================"
echo

# Check if Redis is installed
if ! command -v redis-server &> /dev/null; then
    echo "❌ Redis not found. Please install:"
    echo "   Ubuntu/Debian: sudo apt-get install redis-server"
    echo "   macOS: brew install redis"
    echo "   Or use Docker: docker run -d -p 6379:6379 redis"
    exit 1
fi

# Start Redis in background
redis-server --daemonize yes
echo "✅ Redis started"
sleep 2

# Activate virtual environment
source .venv/bin/activate

# Start Celery Workers
echo
echo "========================================"
echo "Starting Celery Workers"
echo "========================================"
echo

# Start scraping worker in background
echo "Starting Scraping Worker..."
celery -A src.celery_app worker \
    --loglevel=info \
    --queues=scraping \
    --concurrency=2 \
    -n scraping@%h \
    &

sleep 1

# Start parsing worker in background
echo "Starting Parsing Worker..."
celery -A src.celery_app worker \
    --loglevel=info \
    --queues=parsing \
    --concurrency=4 \
    -n parsing@%h \
    &

sleep 1

# Start vectorization worker in background
echo "Starting Vectorization Worker..."
celery -A src.celery_app worker \
    --loglevel=info \
    --queues=vectorization \
    --concurrency=2 \
    -n vectorization@%h \
    &

sleep 1

# Start Flower monitoring dashboard
echo
echo "Starting Flower Monitoring Dashboard..."
celery -A src.celery_app flower --port=5555 &

echo
echo "========================================"
echo "All Services Started!"
echo "========================================"
echo
echo "✅ Redis Server: Running"
echo "✅ Celery Workers: 3 queues"
echo "   - scraping (concurrency: 2)"
echo "   - parsing (concurrency: 4)"
echo "   - vectorization (concurrency: 2)"
echo "✅ Flower Dashboard: http://localhost:5555"
echo
echo "To stop all services:"
echo "  pkill -f celery"
echo "  redis-cli shutdown"
echo "========================================"

# Keep script running
wait
