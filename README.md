# CacheHelper

A simple in-memory caching library for Python.

## Features

- Simple key-value caching
- TTL (Time-to-Live) support
- Function result caching decorator
- Cache statistics

## Installation

```bash
pip install -e .
```

## Usage

```python
from cachehelper import SimpleCache, cached

# Create a cache
cache = SimpleCache("my_cache", default_ttl=300)
cache.set("user:1", {"name": "Alice"})
user = cache.get("user:1")

# Use decorator
@cached("api_cache", ttl=60)
def fetch_data(url):
    return requests.get(url).json()
```

## License

MIT License

