from typing import override

from pydantic import BaseModel, ConfigDict

from infosec.infrastructure.interfaces.process.supervisor import IProcessSupervisor, ProcessInfo
from infosec.infrastructure.interfaces.vault.database_vault import IDatabaseVault, VaultStatus
from infosec.main.config.api import APIConfig
from infosec.presentation.cli.commands.base import CliCommand


class ApiStatusResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    process: ProcessInfo | None
    vault: VaultStatus
    host: str
    port: int
    log_file: str


class ShowApiStatus(CliCommand[None, ApiStatusResponse]):
    def __init__(
        self,
        supervisor: IProcessSupervisor,
        vault: IDatabaseVault,
        api_config: APIConfig,
    ) -> None:
        self._supervisor: IProcessSupervisor = supervisor
        self._vault: IDatabaseVault = vault
        self._api_config: APIConfig = api_config

    @override
    async def execute(self, request: None = None) -> ApiStatusResponse:
        return ApiStatusResponse(
            process=await self._supervisor.status(),
            vault=await self._vault.status(),
            host=self._api_config.host,
            port=self._api_config.port,
            log_file=str(self._supervisor.log_file),
        )
