from typing import override

from pydantic import BaseModel, ConfigDict

from infosec.infrastructure.interfaces.vault.database_vault import IDatabaseVault, VaultStatus
from infosec.presentation.cli.commands.base import CliCommand


class ShowVaultStatusResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    status: VaultStatus


class ShowVaultStatus(CliCommand[None, ShowVaultStatusResponse]):
    def __init__(self, vault: IDatabaseVault) -> None:
        self._vault: IDatabaseVault = vault

    @override
    async def execute(self, request: None = None) -> ShowVaultStatusResponse:
        return ShowVaultStatusResponse(status=await self._vault.status())
