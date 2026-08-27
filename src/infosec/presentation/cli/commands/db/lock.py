from typing import override

from pydantic import BaseModel, ConfigDict

from infosec.infrastructure.interfaces.crypto.key_deriver import Passphrase
from infosec.infrastructure.interfaces.vault.database_vault import IDatabaseVault, VaultStatus
from infosec.presentation.cli.commands.base import CliCommand


class LockVaultRequest(BaseModel):
    model_config = ConfigDict(frozen=True)

    passphrase: Passphrase


class LockVaultResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    vault_path: str


class LockVault(CliCommand[LockVaultRequest, LockVaultResponse]):
    def __init__(self, vault: IDatabaseVault) -> None:
        self._vault: IDatabaseVault = vault

    @override
    async def execute(self, request: LockVaultRequest) -> LockVaultResponse:
        await self._vault.lock(request.passphrase)
        status: VaultStatus = await self._vault.status()
        return LockVaultResponse(vault_path=str(status.vault_path))
