import pytest
import time
from app.services.cache import VerdictCache

def test_cache_hit_and_miss():
    cache = VerdictCache(max_size=10, ttl_seconds=60)
    
    # Miss
    assert cache.get("example.com") is None
    
    # Set and Hit
    val = {"verdict": "blocked", "detection_source": "threat_intel", "confidence_score": 99.0}
    cache.set("example.com", val)
    
    res = cache.get("example.com")
    assert res is not None
    assert res["verdict"] == "blocked"

def test_cache_ttl_expiry(monkeypatch):
    cache = VerdictCache(max_size=10, ttl_seconds=1)
    
    cache.set("example.com", {"verdict": "allowed", "detection_source": "ai_model", "confidence_score": 10.0})
    assert cache.get("example.com") is not None
    
    # Mock time.time() to simulate expiry
    original_time = time.time
    monkeypatch.setattr(time, "time", lambda: original_time() + 2.0)
    
    # Should be expired
    assert cache.get("example.com") is None

def test_cache_max_size_eviction():
    cache = VerdictCache(max_size=2, ttl_seconds=60)
    
    cache.set("1.com", {"v": 1})
    cache.set("2.com", {"v": 2})
    cache.set("3.com", {"v": 3}) # This should evict 1.com (oldest)
    
    assert cache.get("1.com") is None
    assert cache.get("2.com") is not None
    assert cache.get("3.com") is not None

def test_cache_disabled():
    cache = VerdictCache(max_size=10, ttl_seconds=60)
    cache.enabled = False
    
    cache.set("disabled.com", {"v": 1})
    assert cache.get("disabled.com") is None
