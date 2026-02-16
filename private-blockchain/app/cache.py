"""Caching utilities for performance optimization"""

import logging
from typing import Any, Optional, Callable, Dict
from datetime import datetime, timedelta
from functools import wraps

logger = logging.getLogger("healthchain")


class CacheEntry:
    """Represents a cached entry with TTL"""

    def __init__(self, value: Any, ttl_seconds: int = 300):
        """
        Initialize cache entry
        
        Args:
            value: Value to cache
            ttl_seconds: Time to live in seconds
        """
        self.value = value
        self.created_at = datetime.utcnow()
        self.ttl_seconds = ttl_seconds

    def is_expired(self) -> bool:
        """
        Check if entry has expired
        
        Returns:
            True if expired, False otherwise
        """
        expiry_time = self.created_at + timedelta(seconds=self.ttl_seconds)
        return datetime.utcnow() > expiry_time


class SimpleCache:
    """Simple in-memory cache with TTL support"""

    def __init__(self):
        """Initialize cache"""
        self.cache: Dict[str, CacheEntry] = {}
        self.hits = 0
        self.misses = 0

    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found or expired
        """
        if key not in self.cache:
            self.misses += 1
            return None
        
        entry = self.cache[key]
        if entry.is_expired():
            del self.cache[key]
            self.misses += 1
            return None
        
        self.hits += 1
        return entry.value

    def set(self, key: str, value: Any, ttl_seconds: int = 300):
        """
        Set value in cache
        
        Args:
            key: Cache key
            value: Value to cache
            ttl_seconds: Time to live in seconds
        """
        self.cache[key] = CacheEntry(value, ttl_seconds)
        logger.debug(f"Cached {key} with TTL {ttl_seconds}s")

    def delete(self, key: str):
        """
        Delete value from cache
        
        Args:
            key: Cache key
        """
        if key in self.cache:
            del self.cache[key]
            logger.debug(f"Deleted cache entry {key}")

    def clear(self):
        """Clear all cache entries"""
        self.cache.clear()
        logger.info("Cleared all cache entries")

    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics
        
        Returns:
            Cache statistics
        """
        total_requests = self.hits + self.misses
        hit_rate = (self.hits / total_requests * 100) if total_requests > 0 else 0
        
        return {
            "hits": self.hits,
            "misses": self.misses,
            "total_requests": total_requests,
            "hit_rate": hit_rate,
            "cached_items": len(self.cache),
        }


class CacheDecorator:
    """Decorator for caching function results"""

    def __init__(self, cache: SimpleCache, ttl_seconds: int = 300):
        """
        Initialize cache decorator
        
        Args:
            cache: Cache instance
            ttl_seconds: Time to live in seconds
        """
        self.cache = cache
        self.ttl_seconds = ttl_seconds

    def __call__(self, func: Callable) -> Callable:
        """
        Decorate function with caching
        
        Args:
            func: Function to decorate
            
        Returns:
            Decorated function
        """
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Generate cache key from function name and arguments
            cache_key = f"{func.__name__}:{str(args)}:{str(kwargs)}"
            
            # Try to get from cache
            cached_value = self.cache.get(cache_key)
            if cached_value is not None:
                logger.debug(f"Cache hit for {func.__name__}")
                return cached_value
            
            # Call function and cache result
            result = func(*args, **kwargs)
            self.cache.set(cache_key, result, self.ttl_seconds)
            return result
        
        return wrapper


# Global cache instance
_cache: Optional[SimpleCache] = None


def get_cache() -> SimpleCache:
    """Get or create global cache instance"""
    global _cache
    if _cache is None:
        _cache = SimpleCache()
    return _cache


def cache_result(ttl_seconds: int = 300):
    """
    Decorator to cache function results
    
    Args:
        ttl_seconds: Time to live in seconds
        
    Returns:
        Decorated function
    """
    cache = get_cache()
    return CacheDecorator(cache, ttl_seconds)


class PolicyCache:
    """Specialized cache for policies"""

    def __init__(self, cache: SimpleCache):
        """
        Initialize policy cache
        
        Args:
            cache: Cache instance
        """
        self.cache = cache

    def get_policy(self, policy_id: str) -> Optional[Any]:
        """Get cached policy"""
        return self.cache.get(f"policy:{policy_id}")

    def set_policy(self, policy_id: str, policy: Any, ttl_seconds: int = 300):
        """Cache a policy"""
        self.cache.set(f"policy:{policy_id}", policy, ttl_seconds)

    def invalidate_policy(self, policy_id: str):
        """Invalidate cached policy"""
        self.cache.delete(f"policy:{policy_id}")

    def get_policies_by_holder(self, holder_id: str) -> Optional[Any]:
        """Get cached policies for holder"""
        return self.cache.get(f"policies:holder:{holder_id}")

    def set_policies_by_holder(self, holder_id: str, policies: Any, ttl_seconds: int = 300):
        """Cache policies for holder"""
        self.cache.set(f"policies:holder:{holder_id}", policies, ttl_seconds)

    def invalidate_holder_policies(self, holder_id: str):
        """Invalidate cached policies for holder"""
        self.cache.delete(f"policies:holder:{holder_id}")


class ClaimCache:
    """Specialized cache for claims"""

    def __init__(self, cache: SimpleCache):
        """
        Initialize claim cache
        
        Args:
            cache: Cache instance
        """
        self.cache = cache

    def get_claim(self, claim_id: str) -> Optional[Any]:
        """Get cached claim"""
        return self.cache.get(f"claim:{claim_id}")

    def set_claim(self, claim_id: str, claim: Any, ttl_seconds: int = 300):
        """Cache a claim"""
        self.cache.set(f"claim:{claim_id}", claim, ttl_seconds)

    def invalidate_claim(self, claim_id: str):
        """Invalidate cached claim"""
        self.cache.delete(f"claim:{claim_id}")

    def get_claims_by_policy(self, policy_id: str) -> Optional[Any]:
        """Get cached claims for policy"""
        return self.cache.get(f"claims:policy:{policy_id}")

    def set_claims_by_policy(self, policy_id: str, claims: Any, ttl_seconds: int = 300):
        """Cache claims for policy"""
        self.cache.set(f"claims:policy:{policy_id}", claims, ttl_seconds)

    def invalidate_policy_claims(self, policy_id: str):
        """Invalidate cached claims for policy"""
        self.cache.delete(f"claims:policy:{policy_id}")


class FitnessDataCache:
    """Specialized cache for fitness data"""

    def __init__(self, cache: SimpleCache):
        """
        Initialize fitness data cache
        
        Args:
            cache: Cache instance
        """
        self.cache = cache

    def get_fitness_data(self, user_id: str) -> Optional[Any]:
        """Get cached fitness data"""
        return self.cache.get(f"fitness:{user_id}")

    def set_fitness_data(self, user_id: str, data: Any, ttl_seconds: int = 300):
        """Cache fitness data"""
        self.cache.set(f"fitness:{user_id}", data, ttl_seconds)

    def invalidate_fitness_data(self, user_id: str):
        """Invalidate cached fitness data"""
        self.cache.delete(f"fitness:{user_id}")

    def get_discount(self, user_id: str) -> Optional[Any]:
        """Get cached discount"""
        return self.cache.get(f"discount:{user_id}")

    def set_discount(self, user_id: str, discount: Any, ttl_seconds: int = 300):
        """Cache discount"""
        self.cache.set(f"discount:{user_id}", discount, ttl_seconds)

    def invalidate_discount(self, user_id: str):
        """Invalidate cached discount"""
        self.cache.delete(f"discount:{user_id}")


# Global specialized caches
_policy_cache: Optional[PolicyCache] = None
_claim_cache: Optional[ClaimCache] = None
_fitness_cache: Optional[FitnessDataCache] = None


def get_policy_cache() -> PolicyCache:
    """Get or create policy cache"""
    global _policy_cache
    if _policy_cache is None:
        _policy_cache = PolicyCache(get_cache())
    return _policy_cache


def get_claim_cache() -> ClaimCache:
    """Get or create claim cache"""
    global _claim_cache
    if _claim_cache is None:
        _claim_cache = ClaimCache(get_cache())
    return _claim_cache


def get_fitness_cache() -> FitnessDataCache:
    """Get or create fitness data cache"""
    global _fitness_cache
    if _fitness_cache is None:
        _fitness_cache = FitnessDataCache(get_cache())
    return _fitness_cache
