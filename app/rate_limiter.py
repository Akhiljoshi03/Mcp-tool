"""
Simple in-memory token-bucket rate limiter, keyed per API key / client.

This is an original addition on top of the standard FastMCP tutorial code -
it protects tool invocations from being hammered by a single misbehaving
agent, without needing an external dependency like Redis for small deployments.
"""

import time
import threading


class RateLimiter:
    def __init__(self, capacity: int = 20, refill_per_sec: float = 2.0):
        self.capacity = capacity
        self.refill_per_sec = refill_per_sec
        self._buckets: dict[str, tuple[float, float]] = {}  # key -> (tokens, last_refill_ts)
        self._lock = threading.Lock()

    def allow(self, key: str) -> bool:
        now = time.time()
        with self._lock:
            tokens, last = self._buckets.get(key, (self.capacity, now))
            elapsed = now - last
            tokens = min(self.capacity, tokens + elapsed * self.refill_per_sec)

            if tokens < 1:
                self._buckets[key] = (tokens, now)
                return False

            tokens -= 1
            self._buckets[key] = (tokens, now)
            return True
