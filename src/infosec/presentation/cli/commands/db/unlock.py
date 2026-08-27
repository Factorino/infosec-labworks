from typing import override

from pydantic import BaseModel, ConfigDict

from infosec.infrastructure.errors.vault import VaultAlreadyUnlockedError
from infosec.infrastructure.interfaces.crypto.key_deriver import Passphrase
from infosec.infrastructure.interfaces.database.migrator import IMigrator
from infosec.infrastructure.interfaces.vault.database_vault import (
    IDatabaseVault,
    RuntimeInfo,
    VaultState,
    VaultStatus,
)
from infosec.presentation.cli.commands.base import CliCommand


class UnlockVaultRequest(BaseModel):
    model_config = ConfigDict(frozen=True)

    passphrase: Passphrase
    migrate: bool = False


class UnlockVaultResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    runtime: RuntimeInfo


class UnlockVault(CliCommand[UnlockVaultRequest, UnlockVaultResponse]):
    def __init__(self, vault: IDatabaseVault, migrator: IMigrator) -> None:
        self._vault: IDatabaseVault = vault
        self._migrator: IMigrator = migrator

    @override
    async def execute(self, request: UnlockVaultRequest) -> UnlockVaultResponse:
        status: VaultStatus = await self._vault.status()
        if status.state is VaultState.UNLOCKED and status.runtime is not None:
            raise VaultAlreadyUnlockedError(pid=status.runtime.pid or 0)

        runtime: RuntimeInfo = await self._vault.unlock(request.passphrase, take_ownership=False)
        if request.migrate:
            await self._migrator.upgrade_head()

        return UnlockVaultResponse(runtime=runtime)
