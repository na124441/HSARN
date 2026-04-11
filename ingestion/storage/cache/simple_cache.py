# ingestion/storage/cache/simple_cache.py
import asyncio
import time
from collections import OrderedDict
from typing import Any, Optional

from ..logger import get_logger

log = get_logger(__name__)

class SimpleCache:
    """
    Very light‑weight dict‑based cache with optional TTL.
    It stores (key → (value, expiry_timestamp)).
    When the cache exceeds *maxsize* the oldest entry is evicted.
    """

    def __init__(self, maxsize: int = 1024):
        self._store: OrderedDict[str, tuple[Any, Optional[float]]] = OrderedDict()
        self.maxsize = maxsize
        self._lock = asyncio.Lock()

    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Store *value* for *key*; *ttl* is seconds (None = never expires)."""
        async with self._lock:
            expiry = time.time() + ttl if ttl is not None else None
            self._store[key] = (value, expiry)
            self._store.move_to_end(key)  # mark as most‑recent
            if len(self._store) > self.maxsize:
                evicted = self._store.popitem(last=False)
                log.debug("Cache evicted %s (size limit)", evicted[0])

    async def get(self, key: str) -> Optional[Any]:
        """Return cached value or None."""
        async with self._lock:
            entry = self._store.get(key)
            if entry is None:
                return None
            value, expiry = entry
            if expiry is not None and expiry < time.time():
                # expired → drop it
                del self._store[key]
                log.debug("Cache miss (expired) for %s", key)
                return None
            # refresh LRU order
            self._store.move_to_end(key)
            return value

    async def delete(self, key: str) -> None:
        async with self._lock:
            self._store.pop(key, None)

    async def clear(self) -> None:
        async with self._lock:
            self._store.clear()
