"""
Core caching functionality
"""
import time
from functools import wraps
from typing import Any, Callable, Dict, Optional

# Global cache registry
_cache_registry: Dict[str, 'SimpleCache'] = {}


class SimpleCache:
    """
    A simple in-memory cache with TTL support.
    
    Args:
        name: Cache identifier
        default_ttl: Default time-to-live in seconds (None = no expiration)
        
    Example:
        >>> cache = SimpleCache("my_cache", default_ttl=60)
        >>> cache.set("key", "value")
        >>> cache.get("key")
        'value'
    """
    
    def __init__(self, name: str, default_ttl: Optional[int] = None):
        self.name = name
        self.default_ttl = default_ttl
        self._store: Dict[str, Dict[str, Any]] = {}
        self._hits = 0
        self._misses = 0
        _cache_registry[name] = self
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """
        Store a value in the cache.
        
        Args:
            key: Cache key
            value: Value to store
            ttl: Time-to-live in seconds (overrides default)
        """
        expire_at = None
        actual_ttl = ttl if ttl is not None else self.default_ttl
        if actual_ttl is not None:
            expire_at = time.time() + actual_ttl
        
        self._store[key] = {
            'value': value,
            'expire_at': expire_at,
            'created_at': time.time()
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Retrieve a value from the cache.
        
        Args:
            key: Cache key
            default: Default value if key not found or expired
            
        Returns:
            Cached value or default
        """
        if key not in self._store:
            self._misses += 1
            return default
        
        entry = self._store[key]
        
        # Check expiration
        if entry['expire_at'] is not None and time.time() > entry['expire_at']:
            del self._store[key]
            self._misses += 1
            return default
        
        self._hits += 1
        return entry['value']
    
    def delete(self, key: str) -> bool:
        """
        Remove a key from the cache.
        
        Args:
            key: Cache key
            
        Returns:
            True if key existed, False otherwise
        """
        if key in self._store:
            del self._store[key]
            return True
        return False
    
    def clear(self) -> int:
        """
        Clear all entries from the cache.
        
        Returns:
            Number of entries cleared
        """
        count = len(self._store)
        self._store.clear()
        return count
    
    def stats(self) -> Dict[str, Any]:
        """
        Get cache statistics.
        
        Returns:
            Dictionary with cache statistics
        """
        total = self._hits + self._misses
        hit_rate = (self._hits / total * 100) if total > 0 else 0.0
        
        return {
            'name': self.name,
            'size': len(self._store),
            'hits': self._hits,
            'misses': self._misses,
            'hit_rate': round(hit_rate, 2)
        }


def cached(cache_name: str, ttl: Optional[int] = None) -> Callable:
    """
    Decorator to cache function results.
    
    Args:
        cache_name: Name of the cache to use
        ttl: Time-to-live in seconds
        
    Example:
        >>> @cached("api_cache", ttl=300)
        ... def fetch_data(url):
        ...     return requests.get(url).json()
    """
    def decorator(func: Callable) -> Callable:
        if cache_name not in _cache_registry:
            SimpleCache(cache_name, default_ttl=ttl)
        
        @wraps(func)
        def wrapper(*args, **kwargs):
            cache = _cache_registry[cache_name]
            key = f"{func.__name__}:{args}:{kwargs}"
            
            result = cache.get(key)
            if result is not None:
                return result
            
            result = func(*args, **kwargs)
            cache.set(key, result, ttl)
            return result
        
        return wrapper
    return decorator


def get_cache_stats() -> Dict[str, Dict[str, Any]]:
    """
    Get statistics for all registered caches.
    
    Returns:
        Dictionary mapping cache names to their statistics
    """
    return {name: cache.stats() for name, cache in _cache_registry.items()}


def clear_all_caches() -> int:
    """
    Clear all registered caches.
    
    Returns:
        Total number of entries cleared
    """
    total = 0
    for cache in _cache_registry.values():
        total += cache.clear()
    return total

