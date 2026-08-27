from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Self


class AbstractTransactionManager(ABC):
    @abstractmethod
    async def commit(self) -> None: ...

    @abstractmethod
    async def rollback(self) -> None: ...

    @asynccontextmanager
    async def transaction(self) -> AsyncIterator[Self]:
        try:
            yield self
        except Exception:
            await self.rollback()
            raise
        else:
            await self.commit()
