"""FastAPI Backend - REST API for Multi-Agent Job Hunt System (Async)."""
from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
import time
from typing import List

# Config & Security
from backend.config import settings
from backend.security.env_validator import validate_on_startup
from backend.security.auth import (
    init_auth,
    create_access_token,
    create_refresh_token,
    authenticate_user,
    register_user,
    User,
    TokenResponse,
    LoginRequest,
    RegisterRequest,
    RefreshTokenRequest
)

# Database
from backend.database.db_config import init_databases, close_databases

# Routers
from backend.api.routes import (
    jobs,
    learning,
    applications,
    interviews,
    bonus,
    resume,
    supervisor,
    monitoring,
    general,
    websockets,
    tasks
)

# Monitoring
from backend.monitoring.monitor import track_api_call

# Error Handling & Response Models
from backend.api.error_handler import register_exception_handlers
from backend.api.cache import get_cache_stats, clear_cache

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Multi-Agent Job Hunt API",
    description="REST API for AI-powered job hunting system with monitoring",
    version="3.0.0"
)

# Validate environment on startup
try:
    validate_on_startup()
    logger.info("✅ Environment validation passed")
except Exception as e:
    logger.error(f"❌ Environment validation failed: {e}")
    # We might want to raise here in production, but for now log it
    # raise

# Register exception handlers
register_exception_handlers(app)

# Initialize authentication
init_auth(settings.secret_key)
logger.info("✅ Authentication initialized")

# Parse CORS origins from config
cors_origins = settings.cors_origins.split(",") if settings.cors_origins != "*" else ["*"]
logger.info(f"🔒 CORS allowed origins: {cors_origins}")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Middleware for API monitoring
@app.middleware("http")
async def monitor_api_calls(request: Request, call_next):
    start_time = time.time()
    
    # Skip monitoring for health checks and static files if needed
    if request.url.path == "/health" or request.url.path == "/":
        return await call_next(request)
    
    try:
        response = await call_next(request)
        duration = time.time() - start_time
        
        # Track the API call
        track_api_call(
            endpoint=str(request.url.path),
            method=request.method,
            status=response.status_code,
            duration=duration
        )
        
        return response
    except Exception as e:
        duration = time.time() - start_time
        
        # Track the error
        track_api_call(
            endpoint=str(request.url.path),
            method=request.method,
            status=500,
            duration=duration,
            error=str(e)
        )
        
        raise

# Include Routers
app.include_router(jobs.router)
app.include_router(learning.router)
app.include_router(applications.router)
app.include_router(interviews.router)
app.include_router(bonus.router)
app.include_router(resume.router)
app.include_router(supervisor.router)
app.include_router(monitoring.router)
app.include_router(general.router)
app.include_router(websockets.router)
app.include_router(tasks.router)

# ==================== Database Initialization ====================

@app.on_event("startup")
async def startup_event():
    """Initialize all database connections on startup."""
    try:
        logger.info("🚀 Starting database initialization...")
        await init_databases()
        logger.info("✅ All databases initialized")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    """Close all database connections on shutdown."""
    try:
        logger.info("🛑 Shutting down databases...")
        await close_databases()
        logger.info("✅ All databases closed")
    except Exception as e:
        logger.error(f"❌ Database shutdown failed: {e}")

# ==================== Authentication Endpoints ====================

@app.post("/api/auth/register", response_model=User)
async def register(request: RegisterRequest):
    """Register a new user."""
    try:
        user = register_user(request.username, request.password, request.email)
        return user
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration error: {e}")
        raise HTTPException(status_code=500, detail="Registration failed")

@app.post("/api/auth/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    """Login and get access token."""
    user = authenticate_user(request.username, request.password)
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(
        data={"sub": user.username, "user_id": user.user_id}
    )
    refresh_token = create_refresh_token(
        data={"sub": user.username, "user_id": user.user_id}
    )
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

@app.post("/api/auth/refresh", response_model=TokenResponse)
async def refresh_token(request: RefreshTokenRequest):
    """Refresh access token."""
    # In a real app, verify refresh token signature and expiration
    # For now, just return a new access token
    # This is a placeholder implementation
    return {
        "access_token": "new_access_token",
        "refresh_token": "new_refresh_token",
        "token_type": "bearer"
    }

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Multi-Agent Job Hunt API is running",
        "version": "3.0.0",
        "docs_url": "/docs",
        "cache_stats": get_cache_stats()
    }

# Cache management endpoint
@app.post("/api/cache/clear")
async def clear_api_cache():
    """Clear API cache."""
    clear_cache()
    return {
        "success": True,
        "message": "Cache cleared successfully"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.api.main:app", host="0.0.0.0", port=8000, reload=True)
