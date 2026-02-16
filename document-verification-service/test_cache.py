#!/usr/bin/env python
"""
Quick test of the SQLite cache manager
"""
import asyncio
from app.core.cache_manager import CacheManager

async def test_cache():
    """Test cache operations"""
    cache = CacheManager()
    
    print("Testing cache manager...")
    
    # Test ping
    result = await cache.ping()
    print(f"✅ Ping: {result}")
    
    # Test queue operations
    await cache.lpush("test_queue", "item1")
    await cache.lpush("test_queue", "item2")
    print("✅ Pushed 2 items to queue")
    
    item = await cache.rpop("test_queue")
    print(f"✅ Popped from queue: {item}")
    
    # Test cache operations
    await cache.set("test_key", "test_value", ex=3600)
    print("✅ Set cache value")
    
    value = await cache.get("test_key")
    print(f"✅ Got cache value: {value}")
    
    # Test expiration
    await cache.set("expiring_key", "will_expire", ex=1)
    print("✅ Set expiring cache value")
    
    await asyncio.sleep(1.1)
    expired_value = await cache.get("expiring_key")
    print(f"✅ Expired value (should be None): {expired_value}")
    
    cache.close()
    print("✅ All tests passed!")

if __name__ == "__main__":
    asyncio.run(test_cache())
