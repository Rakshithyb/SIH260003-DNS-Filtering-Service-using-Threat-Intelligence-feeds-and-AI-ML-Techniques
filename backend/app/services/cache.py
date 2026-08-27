import time
import threading
from collections import OrderedDict
from app.config import settings
from typing import Optional

class VerdictCache:
    """
    A thread-safe, bounded, in-memory TTL/LRU cache for DNS verdicts.
    """
    def __init__(self, max_size: int = None, ttl_seconds: int = None):
        self.max_size = max_size if max_size is not None else settings.DNS_CACHE_MAX_SIZE
        self.ttl = ttl_seconds if ttl_seconds is not None else settings.DNS_CACHE_TTL
        self.enabled = settings.DNS_CACHE_ENABLED
        self._cache = OrderedDict()
        self._lock = threading.Lock()

    def get(self, key: str) -> Optional[dict]:
        if not self.enabled:
            return None

        with self._lock:
            if key not in self._cache:
                return None
            
            value, expires_at = self._cache[key]
            
            if time.time() > expires_at:
                # Expired
                del self._cache[key]
                return None
                
            # LRU: move to end
            self._cache.move_to_end(key)
            return value

    def set(self, key: str, value: dict):
        if not self.enabled:
            return

        with self._lock:
            if key in self._cache:
                del self._cache[key]
            
            self._cache[key] = (value, time.time() + self.ttl)
            
            # Enforce max size
            if len(self._cache) > self.max_size:
                # Remove first (oldest) item
                self._cache.popitem(last=False)

    def clear(self):
        with self._lock:
            self._cache.clear()

    def delete(self, key: str):
        if not self.enabled:
            return
        with self._lock:
            if key in self._cache:
                del self._cache[key]

# Global singleton instance
verdict_cache = VerdictCache()
