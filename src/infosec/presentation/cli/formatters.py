from datetime import UTC, datetime
from pathlib import Path
from typing import Final

from infosec.domain.enums.user_role import UserRole
from infosec.domain.enums.user_status import UserStatus
from infosec.infrastructure.interfaces.vault.database_vault import VaultState
from infosec.presentation.cli import constants


_UNITS: Final[tuple[str, ...]] = ("Б", "КиБ", "МиБ", "ГиБ")
_STEP: Final[int] = 1024
_TIMESTAMP_FMT: Final[str] = "%d.%m.%Y %H:%M:%S"

_VAULT_STATE_LABELS: Final[dict[VaultState, str]] = {
    VaultState.ABSENT: "не создано",
    VaultState.LOCKED: "зашифровано",
    VaultState.UNLOCKED: "расшифровано",
    VaultState.STALE: "осиротевшая копия",
}

_USER_STATUS_LABELS: Final[dict[UserStatus, str]] = {
    UserStatus.PENDING: "ожидает",
    UserStatus.ACTIVE: "активен",
    UserStatus.BLOCKED: "заблокирован",
}


def size(value: int | None) -> str:
    if value is None:
        return constants.VALUE_NONE

    amount: float = float(value)
    for unit in _UNITS:
        if amount < _STEP:
            return f"{amount:.0f} {unit}" if unit == _UNITS[0] else f"{amount:.1f} {unit}"
        amount /= _STEP
    return f"{amount:.1f} {_UNITS[-1]}"


def moment(value: datetime | None) -> str:
    if value is None:
        return constants.VALUE_NONE
    return value.astimezone().strftime(_TIMESTAMP_FMT)


def elapsed(since: datetime | None) -> str:
    if since is None:
        return constants.VALUE_NONE

    seconds = int((datetime.now(tz=UTC) - since).total_seconds())
    if seconds < 60:
        return f"{seconds} с"
    if seconds < 3600:
        return f"{seconds // 60} мин"
    if seconds < 86400:
        return f"{seconds // 3600} ч {seconds % 3600 // 60} мин"
    return f"{seconds // 86400} сут {seconds % 86400 // 3600} ч"


def path(value: Path | None) -> str:
    if value is None:
        return constants.VALUE_NONE
    return str(value)


def vault_state(state: VaultState) -> tuple[str, str]:
    return _VAULT_STATE_LABELS[state], f"vault.{state.value}"


def user_status(status: UserStatus) -> tuple[str, str]:
    return _USER_STATUS_LABELS[status], f"user.{status.value}"


def user_role(role: UserRole) -> tuple[str, str]:
    if UserRole.ADMIN in role:
        return "админ", "role.admin"
    return "пользов.", "role.user"


def mask(secret: str, visible: int = 0) -> str:
    if visible <= 0 or len(secret) <= visible:
        return "*" * len(secret)
    return secret[:visible] + "*" * (len(secret) - visible)


def months(value: int) -> str:
    if value == 0:
        return constants.VALUE_FOREVER
    return f"{value} мес."
