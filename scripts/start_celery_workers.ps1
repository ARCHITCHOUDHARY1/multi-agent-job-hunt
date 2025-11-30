# PowerShell script to start Celery workers and Redis

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Starting Background Task Processing" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host

# Check for Redis
Write-Host "Checking Redis..." -ForegroundColor Yellow

# Try to start Redis (if installed via Chocolatey or MSI)
$redisProcess = Get-Process redis-server -ErrorAction SilentlyContinue
if (-not $redisProcess) {
    Write-Host "Starting Redis Server..." -ForegroundColor Yellow
    
    # Try different Redis installation paths
    $redisPaths = @(
        "C:\Program Files\Redis\redis-server.exe",
        "C:\Redis\redis-server.exe",
        "$env:ProgramFiles\Redis\redis-server.exe"
    )
    
    $redisFound = $false
    foreach ($path in $redisPaths) {
        if (Test-Path $path) {
            Start-Process -FilePath $path -WindowStyle Minimized
            $redisFound = $true
            Write-Host "✅ Redis started from: $path" -ForegroundColor Green
            break
        }
    }
    
    if (-not $redisFound) {
        Write-Host "❌ Redis not found. Please install Redis:" -ForegroundColor Red
        Write-Host "   Option 1: Chocolatey - choco install redis-64" -ForegroundColor Yellow
        Write-Host "   Option 2: GitHub - https://github.com/microsoftarchive/redis/releases" -ForegroundColor Yellow
        Write-Host "   Option 3: Docker - docker run -d -p 6379:6379 redis" -ForegroundColor Yellow
        Write-Host "   Option 4: WSL - wsl redis-server" -ForegroundColor Yellow
        exit 1
    }
} else {
    Write-Host "✅ Redis already running" -ForegroundColor Green
}

Start-Sleep -Seconds 2

# Activate virtual environment
Write-Host "`nActivating virtual environment..." -ForegroundColor Yellow
& "$PSScriptRoot\.venv\Scripts\Activate.ps1"

# Start Celery Workers
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Starting Celery Workers" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host

# Worker 1: Scraping
Write-Host "Starting Scraping Worker..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd '$PSScriptRoot'; .\.venv\Scripts\Activate.ps1; celery -A src.celery_app worker --loglevel=info --queues=scraping --concurrency=2 --pool=solo -n scraping@%h"
) -WindowStyle Normal

Start-Sleep -Seconds 2

# Worker 2: Parsing
Write-Host "Starting Parsing Worker..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd '$PSScriptRoot'; .\.venv\Scripts\Activate.ps1; celery -A src.celery_app worker --loglevel=info --queues=parsing --concurrency=4 --pool=solo -n parsing@%h"
) -WindowStyle Normal

Start-Sleep -Seconds 2

# Worker 3: Vectorization
Write-Host "Starting Vectorization Worker..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd '$PSScriptRoot'; .\.venv\Scripts\Activate.ps1; celery -A src.celery_app worker --loglevel=info --queues=vectorization --concurrency=2 --pool=solo -n vectorization@%h"
) -WindowStyle Normal

Start-Sleep -Seconds 2

# Start Flower Dashboard
Write-Host "`nStarting Flower Monitoring Dashboard..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd '$PSScriptRoot'; .\.venv\Scripts\Activate.ps1; celery -A src.celery_app flower --port=5555"
) -WindowStyle Normal

Write-Host "`n========================================" -ForegroundColor Green
Write-Host "All Services Started!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host
Write-Host "✅ Redis Server: Running" -ForegroundColor Green
Write-Host "✅ Celery Workers: 3 queues" -ForegroundColor Green
Write-Host "   - scraping (concurrency: 2)" -ForegroundColor Gray
Write-Host "   - parsing (concurrency: 4)" -ForegroundColor Gray
Write-Host "   - vectorization (concurrency: 2)" -ForegroundColor Gray
Write-Host "✅ Flower Dashboard: http://localhost:5555" -ForegroundColor Green
Write-Host
Write-Host "Press any key to continue..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
