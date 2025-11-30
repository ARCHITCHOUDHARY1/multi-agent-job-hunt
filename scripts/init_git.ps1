#!/usr/bin/env pwsh
# Git Initialization Script for Multi-Agent Job Hunt System

Write-Host "`n============================================" -ForegroundColor Cyan
Write-Host "  🚀 Git Repository Initialization" -ForegroundColor Cyan
Write-Host "============================================`n" -ForegroundColor Cyan

# Configure Git user
Write-Host "📝 Configuring Git user..." -ForegroundColor Yellow
git config user.name "Multi-Agent System"
git config user.email "dev@jobhunt.ai"

# Step 1: Configuration Files
Write-Host "`n1️⃣  Adding configuration files..." -ForegroundColor Green
git add .gitignore .env.example requirements.txt pyproject.toml uv.lock
git commit -m "🔧 chore: Add configuration files" -m "- .gitignore: Exclude sensitive files`n- .env.example: Environment template`n- requirements.txt: Dependencies`n- pyproject.toml: Project metadata"

# Step 2: Documentation
Write-Host "`n2️⃣  Adding documentation..." -ForegroundColor Green
git add README.md GIT_GUIDE.md CLEANUP_SUMMARY.md docs/
git commit -m "📝 docs: Add comprehensive documentation" -m "- README.md: Project overview`n- docs/COMPLETE_GUIDE.md: Master guide`n- docs/UI_USAGE_GUIDE.md: UI walkthrough  with screenshots`n- GIT_GUIDE.md: Git usage guide`n- CLEANUP_SUMMARY.md: Cleanup report"

# Step 3: Backend
Write-Host "`n3️⃣  Adding backend code..." -ForegroundColor Green
git add backend/
git commit -m "✨ feat: Add multi-agent backend system" -m "Features:`n- Multi-agent AI system (Search, Match, Improvement, Interview)`n- FastAPI REST API`n- ChromaDB vector database`n- Redis caching`n- Async architecture`n- Security features`n- WebSocket support"

# Step 4: Frontend
Write-Host "`n4️⃣  Adding frontend..." -ForegroundColor Green
git add frontend/
git commit -m "🎨 feat: Add premium dark UI" -m "Features:`n- Premium dark theme with gradients`n- Smooth animations`n- 4 main tabs: Dashboard, Job Matching, AI Assistant, Resume`n- Real-time stats`n- Responsive design`n- Modern UX"

# Step 5: Tests
Write-Host "`n5️⃣  Adding tests..." -ForegroundColor Green
git add tests/
git commit -m "🧪 test: Add comprehensive test suite" -m "- Integration tests`n- Phase-specific tests`n- Full coverage"

# Step 6: Docker & Deployment
Write-Host "`n6️⃣  Adding deployment files..." -ForegroundColor Green
git add docker-compose.yml Dockerfile.backend Dockerfile.frontend nginx.conf render.yaml
git commit -m "🚀 deploy: Add Docker and deployment configs" -m "- docker-compose.yml: Multi-container setup`n- Dockerfile.backend: Backend container`n- Dockerfile.frontend: Frontend container`n- nginx.conf: Reverse proxy`n- render.yaml: Render.com deployment"

# Step 7: Scripts & CI/CD
Write-Host "`n7️⃣  Adding scripts and CI/CD..." -ForegroundColor Green
git add scripts/ .github/ start_celery_workers.* .python-version
git commit -m "🔧 chore: Add scripts and CI/CD" -m "- Celery worker startup scripts`n- GitHub Actions workflows`n- Helper scripts`n- Python version file"

# Step 8: Data directory (structure only)
Write-Host "`n8️⃣  Adding data directory structure..." -ForegroundColor Green
git add data/.gitkeep 2>$null
if ($LASTEXITCODE -eq 0) {
    git commit -m "📁 chore: Add data directory structure"
} else {
    Write-Host "   ⏭️  Skipping data directory (no .gitkeep)" -ForegroundColor Gray
}

# Summary
Write-Host "`n============================================" -ForegroundColor Cyan
Write-Host "  ✅ Git Repository Initialized!" -ForegroundColor Green
Write-Host "============================================`n" -ForegroundColor Cyan

Write-Host "📊 Commit Summary:" -ForegroundColor Yellow
git log --oneline --graph --all

Write-Host "`n📁 Repository Status:" -ForegroundColor Yellow
git status

Write-Host "`n🎯 Next Steps:" -ForegroundColor Cyan
Write-Host "  1. Create remote repository on GitHub/GitLab" -ForegroundColor White
Write-Host "  2. Add remote: git remote add origin <url>" -ForegroundColor White
Write-Host "  3. Push: git push -u origin master" -ForegroundColor White
Write-Host "  4. Create additional branches as needed`n" -ForegroundColor White

Write-Host "💡 Tip: See GIT_GUIDE.md for complete Git workflow!`n" -ForegroundColor Cyan
