@echo off
REM Git Initialization Script for Multi-Agent Job Hunt System

echo ============================================
echo   Git Repository Initialization
echo ============================================
echo.

REM Configure Git user
echo Configuring Git user...
git config user.name "Multi-Agent System"
git config user.email "dev@jobhunt.ai"

REM Step 1: Configuration Files
echo.
echo Step 1: Adding configuration files...
git add .gitignore .env.example requirements.txt pyproject.toml uv.lock
git commit -m "chore: Add configuration files"

REM Step 2: Documentation
echo.
echo Step 2: Adding documentation...
git add README.md GIT_GUIDE.md CLEANUP_SUMMARY.md docs/
git commit -m "docs: Add comprehensive documentation"

REM Step 3: Backend
echo.
echo Step 3: Adding backend code...
git add backend/
git commit -m "feat: Add multi-agent backend system"

REM Step 4: Frontend
echo.
echo Step 4: Adding frontend...
git add frontend/
git commit -m "feat: Add premium dark UI"

REM Step 5: Tests
echo.
echo Step 5: Adding tests...
git add tests/
git commit -m "test: Add comprehensive test suite"

REM Step 6: Docker
echo.
echo Step 6: Adding deployment files...
git add docker-compose.yml Dockerfile.backend Dockerfile.frontend nginx.conf render.yaml
git commit -m "deploy: Add Docker and deployment configs"

REM Step 7: Scripts
echo.
echo Step 7: Adding scripts and CI/CD...
git add scripts/ .github/ start_celery_workers.bat start_celery_workers.ps1 start_celery_workers.sh .python-version
git commit -m "chore: Add scripts and CI/CD"

REM Summary
echo.
echo ============================================
echo   Git Repository Initialized!
echo ============================================
echo.

echo Commit Summary:
git log --oneline --graph --all

echo.
echo Repository Status:
git status

echo.
echo Next Steps:
echo   1. Create remote repository on GitHub/GitLab
echo   2. Add remote: git remote add origin ^<url^>
echo   3. Push: git push -u origin master
echo.
