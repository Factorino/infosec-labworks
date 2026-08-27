from infosec.domain.errors.base import AppError
from infosec.main.exit_codes import ExitCode, exit_code_for
from infosec.presentation.cli import constants
from infosec.presentation.cli.io.output import ConsoleWriter


class CliErrorHandler:
    def __init__(self, writer: ConsoleWriter) -> None:
        self._writer: ConsoleWriter = writer

    def handle(self, error: AppError) -> ExitCode:
        self._writer.failure(str(error))
        return exit_code_for(error)

    def interrupted(self) -> ExitCode:
        self._writer.warning(constants.MSG_INTERRUPTED)
        return ExitCode.PASSPHRASE_REFUSED

    def unexpected(self, error: Exception) -> ExitCode:
        self._writer.failure(f"{type(error).__name__}: {error}")
        return ExitCode.UNEXPECTED
