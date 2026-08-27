from abc import abstractmethod
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path
from typing import Protocol

from pydantic import BaseModel, ConfigDict


class ProcessInfo(BaseModel):
    model_config = ConfigDict(frozen=True)

    pid: int
    started_at: datetime | None = None


class IProcessSupervisor(Protocol):
    @abstractmethod
    async def status(self) -> ProcessInfo | None: ...

    @abstractmethod
    async def spawn(self, command: Sequence[str], env: dict[str, str]) -> ProcessInfo: ...

    @abstractmethod
    async def terminate(self, timeout_seconds: int) -> int: ...

    @abstractmethod
    def tail(self, lines: int) -> list[str]: ...

    @abstractmethod
    def follow(self, lines: int) -> "FollowHandle": ...

    @property
    @abstractmethod
    def log_file(self) -> Path: ...


class FollowHandle(Protocol):
    @abstractmethod
    def __iter__(self) -> "FollowHandle": ...

    @abstractmethod
    def __next__(self) -> str: ...

    @abstractmethod
    def close(self) -> None: ...
