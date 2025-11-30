"""
Multi-Database Configuration - PostgreSQL, Redis, ChromaDB
Optimized architecture for structured data, caching, and vector search.
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy.pool import NullPool
import redis.asyncio as redis
from typing import AsyncGenerator
import logging
from backend.config import settings

logger = logging.getLogger(__name__)

# ==================== PostgreSQL Configuration ====================

# Database URL - Support both sync and async
# For local development, uses SQLite as fallback
DATABASE_URL = getattr(settings, 'database_url', 'sqlite+aiosqlite:///./data/jobhunt.db')

# For PostgreSQL, use:
# DATABASE_URL = "postgresql+asyncpg://user:password@localhost/jobhunt_db"

# Create async engine
async_engine = create_async_engine(
    DATABASE_URL,
    echo=False,  # Set to True for SQL debugging
    future=True,
    pool_pre_ping=True,
    poolclass=NullPool if 'sqlite' in DATABASE_URL else None
)

# Create async session factory
AsyncSessionLocal = async_sessionmaker(
    async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

# Base for SQLAlchemy models
Base = declarative_base()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for getting async database sessions."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            logger.error(f"Database session error: {e}")
            raise
        finally:
            await session.close()


# ==================== Redis Configuration ====================

REDIS_URL = getattr(settings, 'redis_url', 'redis://localhost:6379/0')
REDIS_CACHE_TTL = 300  # 5 minutes default TTL

# Redis client (initialized on startup)
redis_client: redis.Redis = None


async def init_redis():
    """Initialize Redis connection."""
    global redis_client
    try:
        redis_client = await redis.from_url(
            REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
            max_connections=10
        )
        # Test connection
        await redis_client.ping()
        logger.info("✅ Redis connected successfully")
        return redis_client
    except Exception as e:
        logger.warning(f"⚠️  Redis connection failed: {e}. Continuing without cache.")
        redis_client = None
        return None


async def get_redis() -> redis.Redis:
    """Get Redis client."""
    return redis_client


async def close_redis():
    """Close Redis connection."""
    global redis_client
    if redis_client:
        await redis_client.close()
        logger.info("✅ Redis connection closed")


# ==================== ChromaDB Configuration ====================

# ChromaDB is imported from existing chroma_client
# We'll use it for vector embeddings and semantic search


# ==================== Database Initialization ====================

async def init_databases():
    """Initialize all databases."""
    logger.info("🔧 Initializing databases...")
    
    # 1. Initialize PostgreSQL (create tables)
    try:
        async with async_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("✅ PostgreSQL tables created/verified")
    except Exception as e:
        logger.error(f"❌ PostgreSQL initialization failed: {e}")
        raise
    
    # 2. Initialize Redis
    await init_redis()
    
    # 3. ChromaDB is already initialized
    logger.info("✅ ChromaDB already initialized")
    
    logger.info("🎉 All databases initialized successfully")


async def close_databases():
    """Close all database connections."""
    logger.info("🔄 Closing database connections...")
    
    # Close PostgreSQL
    await async_engine.dispose()
    logger.info("✅ PostgreSQL closed")
    
    # Close Redis
    await close_redis()
    
    logger.info("✅ All databases closed")


# ==================== Cache Helpers ====================

async def cache_get(key: str) -> str | None:
    """Get value from Redis cache."""
    if not redis_client:
        return None
    try:
        return await redis_client.get(key)
    except Exception as e:
        logger.warning(f"Cache get error: {e}")
        return None


async def cache_set(key: str, value: str, ttl: int = REDIS_CACHE_TTL):
    """Set value in Redis cache."""
    if not redis_client:
        return
    try:
        await redis_client.setex(key, ttl, value)
    except Exception as e:
        logger.warning(f"Cache set error: {e}")


async def cache_delete(key: str):
    """Delete key from Redis cache."""
    if not redis_client:
        return
    try:
        await redis_client.delete(key)
    except Exception as e:
        logger.warning(f"Cache delete error: {e}")


async def cache_clear_pattern(pattern: str):
    """Clear all keys matching pattern."""
    if not redis_client:
        return
    try:
        keys = await redis_client.keys(pattern)
        if keys:
            await redis_client.delete(*keys)
    except Exception as e:
        logger.warning(f"Cache clear error: {e}")
