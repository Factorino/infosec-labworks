from abc import abstractmethod
from typing import Protocol


class IMigrator(Protocol):
    @abstractmethod
    async def upgrade_head(self) -> None: ...

    @abstractmethod
    async def current_revision(self) -> str | None: ...
