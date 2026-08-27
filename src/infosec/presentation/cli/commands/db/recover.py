from typing import override

from pydantic import BaseModel, ConfigDict

from infosec.infrastructure.errors.vault import VaultLockedError
from infosec.infrastructure.interfaces.crypto.key_deriver import Passphrase
from infosec.infrastructure.interfaces.vault.database_vault import (
    IDatabaseVault,
    RuntimeInfo,
    VaultStatus,
)
from infosec.presentation.cli.commands.base import CliCommand


class RecoverVaultRequest(BaseModel):
    model_config = ConfigDict(frozen=True)

    passphrase: Passphrase | None = None
    discard: bool = False


class RecoverVaultResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    discarded: bool
    orphan: RuntimeInfo


class RecoverVault(CliCommand[RecoverVaultRequest, RecoverVaultResponse]):
    def __init__(self, vault: IDatabaseVault) -> None:
        self._vault: IDatabaseVault = vault

    @override
    async def execute(self, request: RecoverVaultRequest) -> RecoverVaultResponse:
        status: VaultStatus = await self._vault.status()
        orphan: RuntimeInfo | None = status.runtime
        if orphan is None:
            raise VaultLockedError(reason="there is no working copy to recover")

        if request.discard or request.passphrase is None:
            await self._vault.discard_runtime()
            return RecoverVaultResponse(discarded=True, orphan=orphan)

        await self._vault.lock(request.passphrase)
        return RecoverVaultResponse(discarded=False, orphan=orphan)
