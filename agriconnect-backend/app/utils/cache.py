import json
from typing import Any, Optional
from app.config import settings

# Attempt to initialize Redis, fallback to in-memory dict if fails (for SQLite dev ease)
try:
    import redis.asyncio as redis
    redis_client = redis.from_url(settings.REDIS_URL, encoding="utf-8", decode_responses=True)
    USE_REDIS = True
except Exception as e:
    print(f"Redis initialization failed: {e}. Falling back to in-memory cache.")
    redis_client = None
    USE_REDIS = False

# In-memory fallback
_memory_cache = {}

async def cache_get(key: str) -> Optional[str]:
    if USE_REDIS and redis_client:
        try:
            return await redis_client.get(key)
        except Exception:
            pass # Fallthrough if connection drops
    
    # Fallback
    return _memory_cache.get(key)

async def cache_set(key: str, value: str, ttl: int = 300):
    if USE_REDIS and redis_client:
        try:
            await redis_client.setex(key, ttl, value)
            return
        except Exception:
            pass
            
    # Fallback
    _memory_cache[key] = value

async def cache_delete(key: str):
    if USE_REDIS and redis_client:
        try:
            await redis_client.delete(key)
            return
        except Exception:
            pass
            
    # Fallback
    if key in _memory_cache:
        del _memory_cache[key]
