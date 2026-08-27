from dataclasses import field
from typing import ClassVar

from infosec.domain.errors.base import error
from infosec.infrastructure.errors.base import InfrastructureError
from infosec.infrastructure.errors.status_code import StatusCode


@error
class VaultError(InfrastructureError):
    code: ClassVar[str] = StatusCode.VAULT_ERROR
    msg: str = "A vault error occurred"


@error
class VaultNotFoundError(VaultError):
    code: ClassVar[str] = StatusCode.VAULT_NOT_FOUND_ERROR
    msg: str = "Encrypted vault not found at '{path}'"

    path: str = field(kw_only=True)


@error
class VaultAlreadyExistsError(VaultError):
    code: ClassVar[str] = StatusCode.VAULT_ALREADY_EXISTS_ERROR
    msg: str = "Encrypted vault already exists at '{path}'"

    path: str = field(kw_only=True)


@error
class VaultCorruptedError(VaultError):
    code: ClassVar[str] = StatusCode.VAULT_CORRUPTED_ERROR
    msg: str = "Encrypted vault at '{path}' is corrupted: {reason}"

    path: str = field(kw_only=True)
    reason: str = field(default="its header could not be read", kw_only=True)


@error
class VaultLockedError(VaultError):
    code: ClassVar[str] = StatusCode.VAULT_LOCKED_ERROR
    msg: str = "Vault is locked: {reason}"

    reason: str = field(default="unlock it first", kw_only=True)


@error
class VaultAlreadyUnlockedError(VaultError):
    code: ClassVar[str] = StatusCode.VAULT_ALREADY_UNLOCKED_ERROR
    msg: str = "Vault is already unlocked by a running process (pid={pid})"

    pid: int = field(kw_only=True)


@error
class StaleRuntimeError(VaultError):
    code: ClassVar[str] = StatusCode.STALE_RUNTIME_ERROR
    msg: str = (
        "Found decrypted data left behind by a process that is no longer "
        "running (pid={pid}, path='{path}')"
    )

    pid: int = field(kw_only=True)
    path: str = field(kw_only=True)
