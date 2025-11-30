@echo off
setlocal
title Docker Hub Deployment Script

echo ====================================================
echo   🐳 Docker Hub Deployment Helper
echo ====================================================
echo.

REM Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is NOT running!
    echo    Please start Docker Desktop and try again.
    pause
    exit /b 1
)

echo ✅ Docker is running.
echo.

REM Ask for Docker Hub Username
set /p DOCKER_USER="Enter your Docker Hub Username: "

if "%DOCKER_USER%"=="" (
    echo ❌ Username cannot be empty.
    pause
    exit /b 1
)

echo.
echo 🚀 Preparing to build and push for user: %DOCKER_USER%
echo.

REM Build Backend
echo [1/4] 🔨 Building Backend Image...
docker build -t %DOCKER_USER%/jobhunt-backend:latest -f Dockerfile.backend .
if %errorlevel% neq 0 (
    echo ❌ Backend build failed!
    pause
    exit /b 1
)

REM Build Frontend
echo.
echo [2/4] 🔨 Building Frontend Image...
docker build -t %DOCKER_USER%/jobhunt-frontend:latest -f Dockerfile.frontend .
if %errorlevel% neq 0 (
    echo ❌ Frontend build failed!
    pause
    exit /b 1
)

REM Push Backend
echo.
echo [3/4] ⬆️  Pushing Backend Image...
docker push %DOCKER_USER%/jobhunt-backend:latest
if %errorlevel% neq 0 (
    echo ❌ Backend push failed!
    echo    Make sure you are logged in with 'docker login'
    pause
    exit /b 1
)

REM Push Frontend
echo.
echo [4/4] ⬆️  Pushing Frontend Image...
docker push %DOCKER_USER%/jobhunt-frontend:latest
if %errorlevel% neq 0 (
    echo ❌ Frontend push failed!
    pause
    exit /b 1
)

echo.
echo ====================================================
echo   🎉 Deployment Complete!
echo ====================================================
echo.
echo Your images are now live at:
echo   - https://hub.docker.com/r/%architchy%/jobhunt-backend
echo   - https://hub.docker.com/r/%architchy%/jobhunt-frontend
echo.
pause
