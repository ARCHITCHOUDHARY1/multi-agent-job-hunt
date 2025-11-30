"""
Redis Client Configuration
Handles Redis connection and caching operations.
"""
import redis.asyncio as redis
import logging
from backend.config.settings import settings

logger = logging.getLogger(__name__)

REDIS_URL = settings.redis_url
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
