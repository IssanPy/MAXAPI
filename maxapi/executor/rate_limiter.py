"""Token-bucket rate limiter for MAXAPI.

Bounded concurrency is enforced by the executor's asyncio.Semaphore (7D).
The rate limiter is a SEPARATE control — it bounds how many requests per
second leave the client, regardless of concurrency.

Design:
- Token bucket with `requests_per_second` refill rate and `burst_size` cap.
- `acquire()` is async — blocks until a token is available.
- `try_acquire()` is sync — returns True/False without blocking (for callers
  that want to make a scheduling decision).
"""
from __future__ import annotations

import asyncio
import time


class RateLimiter:
    def __init__(self, *, requests_per_second: float = 10.0,
                 burst_size: int | None = None) -> None:
        if requests_per_second <= 0:
            raise ValueError("requests_per_second must be > 0")
        self._rps = requests_per_second
        self._burst = burst_size if burst_size is not None else max(1, int(requests_per_second))
        self._tokens = float(self._burst)
        self._last_refill = time.monotonic()
        self._lock = asyncio.Lock()

    def _refill(self) -> None:
        now = time.monotonic()
        elapsed = now - self._last_refill
        self._last_refill = now
        self._tokens = min(self._burst, self._tokens + elapsed * self._rps)

    def try_acquire(self) -> bool:
        self._refill()
        if self._tokens >= 1.0:
            self._tokens -= 1.0
            return True
        return False

    async def acquire(self) -> None:
        while True:
            async with self._lock:
                self._refill()
                if self._tokens >= 1.0:
                    self._tokens -= 1.0
                    return
                need = 1.0 - self._tokens
                wait = need / self._rps
            await asyncio.sleep(wait)
