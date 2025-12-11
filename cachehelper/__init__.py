"""
CacheHelper - A Simple In-Memory Caching Library

Provides utilities for caching data with expiration support.
"""

__version__ = "0.1.0"

from .core import (
    SimpleCache,
    cached,
    get_cache_stats,
    clear_all_caches
)

__all__ = [
    'SimpleCache',
    'cached',
    'get_cache_stats',
    'clear_all_caches'
]

