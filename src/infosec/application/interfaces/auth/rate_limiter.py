from abc import abstractmethod
from typing import Protocol


class IRateLimiter(Protocol):
    @abstractmethod
    async def get_attempts(self, key: str) -> int: ...

    @abstractmethod
    async def increment(self, key: str) -> int: ...

    @abstractmethod
    async def reset(self, key: str) -> None: ...


class UsernameRateLimiter(IRateLimiter):
    pass


class IPRateLimiter(IRateLimiter):
    pass
