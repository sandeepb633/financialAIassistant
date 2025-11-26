"""In-memory caching manager with TTL support for API responses."""

import time
from typing import Any, Optional, Dict
from functools import wraps
import hashlib
import json
import logging

logger = logging.getLogger(__name__)


class CacheManager:
    """Simple in-memory cache with TTL (Time To Live) support."""

    def __init__(self, default_ttl: int = 300):
        """
        Initialize cache manager.

        Args:
            default_ttl: Default time to live in seconds (default: 5 minutes)
        """
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.default_ttl = default_ttl

    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.

        Args:
            key: Cache key

        Returns:
            Cached value or None if not found/expired
        """
        if key not in self.cache:
            return None

        cache_entry = self.cache[key]

        # Check if expired
        if time.time() > cache_entry['expires_at']:
            del self.cache[key]
            logger.debug(f"Cache expired for key: {key}")
            return None

        logger.debug(f"Cache hit for key: {key}")
        return cache_entry['value']

    def set(self, key: str, value: Any, ttl: Optional[int] = None):
        """
        Set value in cache.

        Args:
            key: Cache key
            value: Value to cache
            ttl: Time to live in seconds (uses default if not provided)
        """
        ttl = ttl or self.default_ttl
        expires_at = time.time() + ttl

        self.cache[key] = {
            'value': value,
            'expires_at': expires_at,
            'created_at': time.time()
        }
        logger.debug(f"Cached value for key: {key} (TTL: {ttl}s)")

    def delete(self, key: str):
        """
        Delete value from cache.

        Args:
            key: Cache key
        """
        if key in self.cache:
            del self.cache[key]
            logger.debug(f"Deleted cache key: {key}")

    def clear(self):
        """Clear all cache entries."""
        self.cache.clear()
        logger.info("Cache cleared")

    def cleanup_expired(self):
        """Remove expired entries from cache."""
        current_time = time.time()
        expired_keys = [
            key for key, entry in self.cache.items()
            if current_time > entry['expires_at']
        ]

        for key in expired_keys:
            del self.cache[key]

        if expired_keys:
            logger.debug(f"Cleaned up {len(expired_keys)} expired cache entries")

    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics.

        Returns:
            Dictionary with cache statistics
        """
        self.cleanup_expired()
        return {
            'total_entries': len(self.cache),
            'total_size_bytes': sum(len(str(v['value'])) for v in self.cache.values()),
            'oldest_entry_age': min(
                (time.time() - v['created_at'] for v in self.cache.values()),
                default=0
            )
        }


def cache_key(*args, **kwargs) -> str:
    """
    Generate cache key from arguments.

    Args:
        *args: Positional arguments
        **kwargs: Keyword arguments

    Returns:
        Hash-based cache key
    """
    key_data = {
        'args': args,
        'kwargs': kwargs
    }
    key_str = json.dumps(key_data, sort_keys=True)
    return hashlib.md5(key_str.encode()).hexdigest()


def cached(ttl: int = 300, cache_manager: Optional[CacheManager] = None):
    """
    Decorator for caching function results.

    Args:
        ttl: Time to live in seconds
        cache_manager: Cache manager instance (creates new if not provided)

    Returns:
        Decorated function
    """
    if cache_manager is None:
        cache_manager = CacheManager(default_ttl=ttl)

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Generate cache key
            key = f"{func.__name__}:{cache_key(*args, **kwargs)}"

            # Try to get from cache
            cached_value = cache_manager.get(key)
            if cached_value is not None:
                return cached_value

            # Call function and cache result
            result = func(*args, **kwargs)
            if result is not None:
                cache_manager.set(key, result, ttl)

            return result

        # Add cache management methods to wrapper
        wrapper.cache_clear = lambda: cache_manager.clear()
        wrapper.cache_stats = lambda: cache_manager.get_stats()

        return wrapper

    return decorator


# Global cache instance
global_cache = CacheManager(default_ttl=300)


if __name__ == "__main__":
    # Test the cache
    logging.basicConfig(level=logging.DEBUG)

    cache = CacheManager(default_ttl=5)

    # Test basic operations
    print("Testing Cache Manager...")

    cache.set("test_key", "test_value", ttl=2)
    print(f"Get test_key: {cache.get('test_key')}")

    print("Waiting 3 seconds for expiration...")
    time.sleep(3)
    print(f"Get test_key after expiration: {cache.get('test_key')}")

    # Test decorator
    @cached(ttl=2, cache_manager=cache)
    def expensive_function(x, y):
        print(f"Computing {x} + {y}...")
        return x + y

    print("\nTesting cached decorator:")
    print(f"Result 1: {expensive_function(2, 3)}")
    print(f"Result 2 (cached): {expensive_function(2, 3)}")

    print(f"\nCache stats: {cache.get_stats()}")
