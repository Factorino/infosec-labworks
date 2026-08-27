import os
import sys
from typing import override

from pydantic import BaseModel, ConfigDict

from infosec.infrastructure.errors.process import ApiNotRunningError
from infosec.infrastructure.interfaces.crypto.key_deriver import Passphrase
from infosec.infrastructure.interfaces.process.supervisor import IProcessSupervisor, ProcessInfo
from infosec.infrastructure.interfaces.vault.database_vault import IDatabaseVault
from infosec.main.config.api import APIConfig
from infosec.main.config.cli import CliConfig
from infosec.main.config.vault import VaultConfig
from infosec.presentation.cli.commands.base import CliCommand


_API_MODULE: str = "infosec.main.api"


class RestartApiRequest(BaseModel):
    model_config = ConfigDict(frozen=True)

    passphrase: Passphrase


class RestartApiResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    stopped_pid: int | None
    process: ProcessInfo
    host: str
    port: int


class RestartApi(CliCommand[RestartApiRequest, RestartApiResponse]):
    def __init__(
        self,
        vault: IDatabaseVault,
        supervisor: IProcessSupervisor,
        api_config: APIConfig,
        vault_config: VaultConfig,
        cli_config: CliConfig,
    ) -> None:
        self._vault: IDatabaseVault = vault
        self._supervisor: IProcessSupervisor = supervisor
        self._api_config: APIConfig = api_config
        self._vault_config: VaultConfig = vault_config
        self._cli_config: CliConfig = cli_config

    @override
    async def execute(self, request: RestartApiRequest) -> RestartApiResponse:
        stopped: int | None
        try:
            stopped = await self._supervisor.terminate(self._cli_config.stop_timeout_seconds)
        except ApiNotRunningError:
            # Restarting something already stopped is just a start.
            stopped = None

        await self._vault.verify(request.passphrase)

        env: dict[str, str] = dict(os.environ)
        env[self._vault_config.passphrase_env] = request.passphrase

        process: ProcessInfo = await self._supervisor.spawn(
            command=[sys.executable, "-m", _API_MODULE],
            env=env,
        )

        return RestartApiResponse(
            stopped_pid=stopped,
            process=process,
            host=self._api_config.host,
            port=self._api_config.port,
        )
