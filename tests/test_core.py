"""
Tests for core caching functionality
"""
import time
import unittest

from cachehelper import SimpleCache, cached, get_cache_stats, clear_all_caches


class TestSimpleCache(unittest.TestCase):
    """Tests for SimpleCache class"""
    
    def setUp(self):
        self.cache = SimpleCache("test_cache")
    
    def tearDown(self):
        self.cache.clear()
    
    def test_set_and_get(self):
        """Test basic set and get operations"""
        self.cache.set("key1", "value1")
        self.assertEqual(self.cache.get("key1"), "value1")
    
    def test_get_missing_key(self):
        """Test get with missing key returns default"""
        self.assertIsNone(self.cache.get("nonexistent"))
        self.assertEqual(self.cache.get("nonexistent", "default"), "default")
    
    def test_delete(self):
        """Test delete operation"""
        self.cache.set("key1", "value1")
        self.assertTrue(self.cache.delete("key1"))
        self.assertIsNone(self.cache.get("key1"))
        self.assertFalse(self.cache.delete("nonexistent"))
    
    def test_clear(self):
        """Test clear operation"""
        self.cache.set("key1", "value1")
        self.cache.set("key2", "value2")
        count = self.cache.clear()
        self.assertEqual(count, 2)
        self.assertIsNone(self.cache.get("key1"))
    
    def test_ttl_expiration(self):
        """Test TTL expiration"""
        cache = SimpleCache("ttl_test", default_ttl=1)
        cache.set("key1", "value1")
        self.assertEqual(cache.get("key1"), "value1")
        time.sleep(1.1)
        self.assertIsNone(cache.get("key1"))
    
    def test_stats(self):
        """Test cache statistics"""
        self.cache.set("key1", "value1")
        self.cache.get("key1")  # hit
        self.cache.get("key2")  # miss
        
        stats = self.cache.stats()
        self.assertEqual(stats['hits'], 1)
        self.assertEqual(stats['misses'], 1)
        self.assertEqual(stats['hit_rate'], 50.0)


class TestCachedDecorator(unittest.TestCase):
    """Tests for cached decorator"""
    
    def setUp(self):
        clear_all_caches()
        self.call_count = 0
    
    def test_cached_function(self):
        """Test that cached decorator caches results"""
        @cached("func_cache")
        def expensive_func(x):
            self.call_count += 1
            return x * 2
        
        result1 = expensive_func(5)
        result2 = expensive_func(5)
        
        self.assertEqual(result1, 10)
        self.assertEqual(result2, 10)
        self.assertEqual(self.call_count, 1)


class TestUtilityFunctions(unittest.TestCase):
    """Tests for utility functions"""
    
    def test_get_cache_stats(self):
        """Test get_cache_stats returns all cache stats"""
        cache1 = SimpleCache("stats_test_1")
        cache1.set("key", "value")
        
        stats = get_cache_stats()
        self.assertIn("stats_test_1", stats)
    
    def test_clear_all_caches(self):
        """Test clear_all_caches clears all caches"""
        cache1 = SimpleCache("clear_test_1")
        cache2 = SimpleCache("clear_test_2")
        cache1.set("key1", "value1")
        cache2.set("key2", "value2")
        
        total = clear_all_caches()
        self.assertEqual(total, 2)


if __name__ == "__main__":
    unittest.main()

