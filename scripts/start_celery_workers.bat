@echo off
REM Start Redis Server (must be installed separately)
echo ========================================
echo Starting Redis Server
echo ========================================
echo.
echo NOTE: Redis must be installed on Windows
echo Download from: https://github.com/microsoftarchive/redis/releases
echo Or use WSL/Docker
echo.
echo Starting Redis...
start "Redis Server" redis-server
timeout /t 3

REM Start Celery Workers
echo ========================================
echo Starting Celery Workers
echo ========================================
echo.

call .venv\Scripts\activate.bat

REM Start scraping worker
echo Starting Scraping Worker...
start "Celery Worker - Scraping" celery -A src.celery_app worker --loglevel=info --queues=scraping --concurrency=2 --pool=solo -n scraping@%%h

REM Start parsing worker  
echo Starting Parsing Worker...
start "Celery Worker - Parsing" celery -A src.celery_app worker --loglevel=info --queues=parsing --concurrency=4 --pool=solo -n parsing@%%h

REM Start vectorization worker
echo Starting Vectorization Worker...
start "Celery Worker - Vectorization" celery -A src.celery_app worker --loglevel=info --queues=vectorization --concurrency=2 --pool=solo -n vectorization@%%h

REM Start Flower monitoring (optional)
echo.
echo Starting Flower Monitoring Dashboard...
start "Flower Dashboard" celery -A src.celery_app flower --port=5555

echo.
echo ========================================
echo All Services Started!
echo ========================================
echo.
echo Redis Server: Running in separate window
echo Celery Workers: 3 queues (scraping, parsing, vectorization)
echo Flower Dashboard: http://localhost:5555
echo.
echo Press Ctrl+C in each window to stop services
echo ========================================
pause
