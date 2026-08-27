from collections.abc import Mapping
from enum import IntEnum
from types import MappingProxyType
from typing import Final

from infosec.domain.errors.base import AppError, ValidationError
from infosec.infrastructure.errors.crypto import (
    InvalidPassphraseError,
    PassphraseRequiredError,
)
from infosec.infrastructure.errors.process import (
    ApiAlreadyRunningError,
    ApiNotRunningError,
)
from infosec.infrastructure.errors.vault import VaultError


class ExitCode(IntEnum):
    OK = 0
    USAGE = 1
    PASSPHRASE_REFUSED = 2
    PASSPHRASE_INVALID = 3
    VAULT_ERROR = 4
    API_NOT_RUNNING = 5
    API_ALREADY_RUNNING = 6
    UNEXPECTED = 70


_EXIT_CODES: Final[Mapping[type[AppError], ExitCode]] = MappingProxyType(
    {
        PassphraseRequiredError: ExitCode.PASSPHRASE_REFUSED,
        InvalidPassphraseError: ExitCode.PASSPHRASE_INVALID,
        ApiAlreadyRunningError: ExitCode.API_ALREADY_RUNNING,
        ApiNotRunningError: ExitCode.API_NOT_RUNNING,
        VaultError: ExitCode.VAULT_ERROR,
        ValidationError: ExitCode.USAGE,
        AppError: ExitCode.UNEXPECTED,
    }
)


def exit_code_for(error: AppError) -> ExitCode:
    for cls in type(error).mro():
        if cls in _EXIT_CODES:
            return _EXIT_CODES[cls]
    return ExitCode.UNEXPECTED
