"""
Redis client wrapper - uses SQLite cache manager for local development
No external Redis server required
"""
from loguru import logger
from app.core.cache_manager import get_cache_manager, close_cache_manager

# Global Redis client (actually cache manager)
redis_client = None


async def connect_redis():
    """Initialize cache manager (replaces Redis)"""
    global redis_client
    
    try:
        logger.info("🔄 Initializing cache manager (SQLite-based, no Redis required)")
        redis_client = await get_cache_manager()
        
        # Test connection
        await redis_client.ping()
        logger.info("✅ Cache manager connected successfully")
        
    except Exception as e:
        logger.error(f"❌ Failed to initialize cache manager: {e}")
        raise


async def close_redis():
    """Close cache manager"""
    global redis_client
    
    if redis_client:
        await close_cache_manager()
        redis_client = None
        logger.info("🔌 Cache manager closed")


def get_redis_client():
    """Get the cache manager (replaces Redis client)"""
    return redis_client
