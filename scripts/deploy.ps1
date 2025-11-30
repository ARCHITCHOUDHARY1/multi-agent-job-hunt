# Quick Production Start Script
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  PRODUCTION DEPLOYMENT - DOCKER" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Check Docker
Write-Host "Checking Docker..." -ForegroundColor Yellow
if (!(Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: Docker not found!" -ForegroundColor Red
    Write-Host "Please install Docker Desktop from: https://www.docker.com/products/docker-desktop" -ForegroundColor Red
    exit 1
}

Write-Host "Docker found!`n" -ForegroundColor Green

# Check .env file
if (!(Test-Path .env)) {
    Write-Host "WARNING: .env file not found!" -ForegroundColor Yellow
    Write-Host "Creating from .env.example..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "Please edit .env with your API keys`n" -ForegroundColor Yellow
}

# Build containers
Write-Host "Building Docker containers..." -ForegroundColor Yellow
docker-compose build

if ($LASTEXITCODE -eq 0) {
    Write-Host "Build successful!`n" -ForegroundColor Green
    
    # Start services
    Write-Host "Starting services..." -ForegroundColor Yellow
    docker-compose up -d
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "`n========================================" -ForegroundColor Green
        Write-Host "  DEPLOYMENT SUCCESSFUL!" -ForegroundColor Green
        Write-Host "========================================`n" -ForegroundColor Green
        
        Write-Host "Access your system:" -ForegroundColor Cyan
        Write-Host "  Frontend:  http://localhost" -ForegroundColor White
        Write-Host "  API:       http://localhost/api" -ForegroundColor White
        Write-Host "  API Docs:  http://localhost/api/docs`n" -ForegroundColor White
        
        Write-Host "View logs:" -ForegroundColor Cyan
        Write-Host "  docker-compose logs -f`n" -ForegroundColor White
        
        Write-Host "Stop services:" -ForegroundColor Cyan
        Write-Host "  docker-compose down`n" -ForegroundColor White
    } else {
        Write-Host "ERROR: Failed to start services" -ForegroundColor Red
    }
} else {
    Write-Host "ERROR: Build failed" -ForegroundColor Red
}
