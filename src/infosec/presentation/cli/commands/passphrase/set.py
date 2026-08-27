from typing import override

from dishka import AsyncContainer
from pydantic import BaseModel, ConfigDict

from infosec.infrastructure.errors.vault import VaultAlreadyExistsError
from infosec.infrastructure.interfaces.crypto.key_deriver import Passphrase
from infosec.infrastructure.interfaces.vault.database_vault import (
    IDatabaseVault,
    VaultState,
    VaultStatus,
)
from infosec.main.store import prepare_store
from infosec.presentation.cli.commands.base import CliCommand


class SetPassphraseRequest(BaseModel):
    model_config = ConfigDict(frozen=True)

    passphrase: Passphrase


class SetPassphraseResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    vault_path: str


class SetPassphrase(CliCommand[SetPassphraseRequest, SetPassphraseResponse]):
    def __init__(self, container: AsyncContainer, vault: IDatabaseVault) -> None:
        self._container: AsyncContainer = container
        self._vault: IDatabaseVault = vault

    @override
    async def execute(self, request: SetPassphraseRequest) -> SetPassphraseResponse:
        status: VaultStatus = await self._vault.status()
        if status.state is not VaultState.ABSENT:
            raise VaultAlreadyExistsError(path=str(status.vault_path))

        await prepare_store(self._container, request.passphrase)
        return SetPassphraseResponse(vault_path=str(status.vault_path))
