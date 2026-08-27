from collections import deque
from datetime import UTC, datetime, timedelta
from typing import override

from infosec.application.interfaces.auth.rate_limiter import (
    IPRateLimiter,
    IRateLimiter,
    UsernameRateLimiter,
)


class InMemoryRateLimiter(IRateLimiter):
    def __init__(self, window: timedelta) -> None:
        if window <= timedelta(0):
            raise ValueError("Rate limiter window must be positive")

        self._window: timedelta = window
        self._events: dict[str, deque[datetime]] = {}

    @override
    async def get_attempts(self, key: str) -> int:
        self._evict(key)
        bucket: deque[datetime] | None = self._events.get(key)
        return len(bucket) if bucket is not None else 0

    @override
    async def increment(self, key: str) -> int:
        self._evict(key)
        bucket: deque[datetime] = self._events.setdefault(key, deque())
        bucket.append(datetime.now(tz=UTC))
        return len(bucket)

    @override
    async def reset(self, key: str) -> None:
        self._events.pop(key, None)

    def _evict(self, key: str) -> None:
        bucket: deque[datetime] | None = self._events.get(key)
        if bucket is None:
            return

        cutoff: datetime = datetime.now(tz=UTC) - self._window
        while bucket and bucket[0] < cutoff:
            bucket.popleft()

        if not bucket:
            self._events.pop(key, None)


class InMemoryUsernameRateLimiter(InMemoryRateLimiter, UsernameRateLimiter):
    pass


class InMemoryIPRateLimiter(InMemoryRateLimiter, IPRateLimiter):
    pass
