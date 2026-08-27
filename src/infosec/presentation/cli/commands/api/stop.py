from typing import override

from pydantic import BaseModel, ConfigDict

from infosec.infrastructure.interfaces.process.supervisor import IProcessSupervisor
from infosec.infrastructure.interfaces.vault.database_vault import (
    IDatabaseVault,
    VaultState,
    VaultStatus,
)
from infosec.main.config.cli import CliConfig
from infosec.presentation.cli.commands.base import CliCommand


class StopApiResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    pid: int
    vault_state: VaultState


class StopApi(CliCommand[None, StopApiResponse]):
    def __init__(
        self,
        supervisor: IProcessSupervisor,
        vault: IDatabaseVault,
        config: CliConfig,
    ) -> None:
        self._supervisor: IProcessSupervisor = supervisor
        self._vault: IDatabaseVault = vault
        self._config: CliConfig = config

    @override
    async def execute(self, request: None = None) -> StopApiResponse:
        pid: int = await self._supervisor.terminate(self._config.stop_timeout_seconds)
        status: VaultStatus = await self._vault.status()
        return StopApiResponse(pid=pid, vault_state=status.state)
