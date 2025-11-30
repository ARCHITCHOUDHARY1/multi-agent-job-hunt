"""Simple caching layer for API responses."""
import json
import hashlib
from typing import Optional, Any, Callable
from datetime import datetime, timedelta
from functools import wraps
import asyncio
import logging

logger = logging.getLogger(__name__)

# In-memory cache (for now, can be replaced with Redis later)
_cache: dict = {}
_cache_expiry: dict = {}


def _generate_cache_key(prefix: str, *args, **kwargs) -> str:
    """Generate a cache key from function arguments."""
    key_parts = [prefix]
    
    # Add args
    for arg in args:
        if isinstance(arg, (str, int, float, bool)):
            key_parts.append(str(arg))
        else:
            key_parts.append(str(type(arg).__name__))
    
    # Add kwargs
    for k, v in sorted(kwargs.items()):
        if isinstance(v, (str, int, float, bool)):
            key_parts.append(f"{k}:{v}")
    
    key_string = ":".join(key_parts)
    # Hash for consistent length
    return hashlib.md5(key_string.encode()).hexdigest()


def get_cached(key: str) -> Optional[Any]:
    """Get value from cache if not expired."""
    if key not in _cache:
        return None
    
    # Check expiry
    if key in _cache_expiry:
        if datetime.utcnow() > _cache_expiry[key]:
            # Expired, remove it
            del _cache[key]
            del _cache_expiry[key]
            logger.debug(f"Cache expired: {key}")
            return None
    
    logger.debug(f"Cache hit: {key}")
    return _cache[key]


def set_cached(key: str, value: Any, ttl_seconds: int = 300):
    """Set value in cache with TTL."""
    _cache[key] = value
    _cache_expiry[key] = datetime.utcnow() + timedelta(seconds=ttl_seconds)
    logger.debug(f"Cache set: {key} (TTL: {ttl_seconds}s)")


def clear_cache(pattern: Optional[str] = None):
    """Clear cache entries matching pattern, or all if pattern is None."""
    if pattern is None:
        _cache.clear()
        _cache_expiry.clear()
        logger.info("Cache cleared (all)")
    else:
        keys_to_delete = [k for k in _cache.keys() if pattern in k]
        for key in keys_to_delete:
            del _cache[key]
            if key in _cache_expiry:
                del _cache_expiry[key]
        logger.info(f"Cache cleared: {len(keys_to_delete)} entries matching '{pattern}'")


def cached(ttl_seconds: int = 300, key_prefix: str = "cache"):
    """
    Decorator to cache function results.
    
    Args:
        ttl_seconds: Time to live in seconds
        key_prefix: Prefix for cache key
    """
    def decorator(func: Callable):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            # Generate cache key
            cache_key = _generate_cache_key(key_prefix, *args, **kwargs)
            
            # Check cache
            cached_value = get_cached(cache_key)
            if cached_value is not None:
                return cached_value
            
            # Call function
            result = await func(*args, **kwargs)
            
            # Cache result
            set_cached(cache_key, result, ttl_seconds)
            
            return result
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            # Generate cache key
            cache_key = _generate_cache_key(key_prefix, *args, **kwargs)
            
            # Check cache
            cached_value = get_cached(cache_key)
            if cached_value is not None:
                return cached_value
            
            # Call function
            result = func(*args, **kwargs)
            
            # Cache result
            set_cached(cache_key, result, ttl_seconds)
            
            return result
        
        # Return appropriate wrapper based on function type
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator


# Cache statistics

def get_cache_stats() -> dict:
    """Get cache statistics."""
    total_entries = len(_cache)
    expired_entries = sum(
        1 for key in _cache_expiry
        if datetime.utcnow() > _cache_expiry[key]
    )
    
    return {
        "total_entries": total_entries,
        "expired_entries": expired_entries,
        "active_entries": total_entries - expired_entries,
        "memory_size_bytes": sum(
            len(json.dumps(v, default=str).encode())
            for v in _cache.values()
        )
    }
