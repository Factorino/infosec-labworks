from typing import override

from pydantic import BaseModel, ConfigDict

from infosec.infrastructure.interfaces.process.supervisor import IProcessSupervisor
from infosec.main.config.cli import CliConfig
from infosec.presentation.cli.commands.base import CliCommand


class ReadLogsRequest(BaseModel):
    model_config = ConfigDict(frozen=True)

    lines: int | None = None


class ReadLogsResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    lines: list[str]
    log_file: str


class ReadLogs(CliCommand[ReadLogsRequest, ReadLogsResponse]):
    def __init__(self, supervisor: IProcessSupervisor, config: CliConfig) -> None:
        self._supervisor: IProcessSupervisor = supervisor
        self._config: CliConfig = config

    @override
    async def execute(self, request: ReadLogsRequest) -> ReadLogsResponse:
        count: int = request.lines if request.lines is not None else self._config.log_tail_lines
        return ReadLogsResponse(
            lines=self._supervisor.tail(count),
            log_file=str(self._supervisor.log_file),
        )
