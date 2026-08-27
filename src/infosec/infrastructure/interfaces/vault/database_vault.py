from abc import abstractmethod
from datetime import datetime
from enum import StrEnum
from pathlib import Path
from typing import Protocol

from pydantic import BaseModel, ConfigDict

from infosec.infrastructure.interfaces.crypto.key_deriver import Passphrase


class VaultState(StrEnum):
    ABSENT = "absent"
    LOCKED = "locked"
    UNLOCKED = "unlocked"
    STALE = "stale"


class RuntimeInfo(BaseModel):
    model_config = ConfigDict(frozen=True)

    database_path: Path
    pid: int | None
    unlocked_at: datetime


class VaultStatus(BaseModel):
    model_config = ConfigDict(frozen=True)

    state: VaultState
    vault_path: Path
    vault_size: int | None = None
    vault_modified_at: datetime | None = None
    runtime: RuntimeInfo | None = None


class IDatabaseVault(Protocol):
    @abstractmethod
    async def status(self) -> VaultStatus: ...

    @abstractmethod
    async def verify(self, passphrase: Passphrase) -> None: ...

    @abstractmethod
    async def initialize(self, passphrase: Passphrase) -> RuntimeInfo: ...

    @abstractmethod
    async def unlock(self, passphrase: Passphrase, take_ownership: bool = True) -> RuntimeInfo: ...

    @abstractmethod
    async def lock(self, passphrase: Passphrase | None = None) -> None: ...

    @abstractmethod
    async def rekey(self, current: Passphrase, new: Passphrase) -> None: ...

    @abstractmethod
    async def discard_runtime(self) -> None: ...
