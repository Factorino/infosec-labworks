from typing import override

from pydantic import BaseModel, ConfigDict

from infosec.infrastructure.interfaces.process.supervisor import IProcessSupervisor, ProcessInfo
from infosec.infrastructure.interfaces.vault.database_vault import IDatabaseVault, VaultStatus
from infosec.main.config.about import AboutInfo
from infosec.main.config.config import Config
from infosec.presentation.cli.commands.base import CliCommand


class DoctorResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    about: AboutInfo
    vault: VaultStatus
    process: ProcessInfo | None
    runtime_dir: str
    config_driver: str
    api_endpoint: str


class Doctor(CliCommand[None, DoctorResponse]):
    def __init__(
        self,
        config: Config,
        about: AboutInfo,
        vault: IDatabaseVault,
        supervisor: IProcessSupervisor,
    ) -> None:
        self._config: Config = config
        self._about: AboutInfo = about
        self._vault: IDatabaseVault = vault
        self._supervisor: IProcessSupervisor = supervisor

    @override
    async def execute(self, request: None = None) -> DoctorResponse:
        return DoctorResponse(
            about=self._about,
            vault=await self._vault.status(),
            process=await self._supervisor.status(),
            runtime_dir=str(self._config.vault.runtime_root),
            config_driver=self._config.database.driver,
            api_endpoint=f"http://{self._config.api.host}:{self._config.api.port}",
        )
