from typing import override

from pydantic import BaseModel, ConfigDict

from infosec.infrastructure.errors.vault import VaultLockedError, VaultNotFoundError
from infosec.infrastructure.interfaces.crypto.key_deriver import Passphrase
from infosec.infrastructure.interfaces.vault.database_vault import (
    IDatabaseVault,
    VaultState,
    VaultStatus,
)
from infosec.presentation.cli.commands.base import CliCommand


class ChangePassphraseRequest(BaseModel):
    model_config = ConfigDict(frozen=True)

    current: Passphrase
    new: Passphrase


class ChangePassphraseResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    vault_path: str


class ChangePassphrase(CliCommand[ChangePassphraseRequest, ChangePassphraseResponse]):
    def __init__(self, vault: IDatabaseVault) -> None:
        self._vault: IDatabaseVault = vault

    @override
    async def execute(self, request: ChangePassphraseRequest) -> ChangePassphraseResponse:
        status: VaultStatus = await self._vault.status()

        if status.state is VaultState.ABSENT:
            raise VaultNotFoundError(path=str(status.vault_path))
        if status.state is not VaultState.LOCKED:
            raise VaultLockedError(
                reason="stop the server and lock the store before changing the passphrase"
            )

        await self._vault.rekey(request.current, request.new)
        return ChangePassphraseResponse(vault_path=str(status.vault_path))
