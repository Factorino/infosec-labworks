import os
import sys
from typing import override

from pydantic import BaseModel, ConfigDict

from infosec.infrastructure.interfaces.crypto.key_deriver import Passphrase
from infosec.infrastructure.interfaces.process.supervisor import IProcessSupervisor, ProcessInfo
from infosec.infrastructure.interfaces.vault.database_vault import IDatabaseVault
from infosec.main.config.api import APIConfig
from infosec.main.config.vault import VaultConfig
from infosec.presentation.cli.commands.base import CliCommand


_API_MODULE: str = "infosec.main.api"


class StartApiRequest(BaseModel):
    model_config = ConfigDict(frozen=True)

    passphrase: Passphrase


class StartApiResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    process: ProcessInfo
    host: str
    port: int
    log_file: str


class StartApi(CliCommand[StartApiRequest, StartApiResponse]):
    def __init__(
        self,
        vault: IDatabaseVault,
        supervisor: IProcessSupervisor,
        api_config: APIConfig,
        vault_config: VaultConfig,
    ) -> None:
        self._vault: IDatabaseVault = vault
        self._supervisor: IProcessSupervisor = supervisor
        self._api_config: APIConfig = api_config
        self._vault_config: VaultConfig = vault_config

    @override
    async def execute(self, request: StartApiRequest) -> StartApiResponse:
        await self._vault.verify(request.passphrase)

        env: dict[str, str] = dict(os.environ)
        env[self._vault_config.passphrase_env] = request.passphrase

        process: ProcessInfo = await self._supervisor.spawn(
            command=[sys.executable, "-m", _API_MODULE],
            env=env,
        )

        return StartApiResponse(
            process=process,
            host=self._api_config.host,
            port=self._api_config.port,
            log_file=str(self._supervisor.log_file),
        )
