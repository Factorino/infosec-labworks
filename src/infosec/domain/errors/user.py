from dataclasses import field
from typing import ClassVar

from infosec.domain.enums.user_status import UserStatus
from infosec.domain.errors.base import DomainError, error
from infosec.domain.errors.status_code import StatusCode


@error
class InvalidStatusTransitionError(DomainError):
    code: ClassVar[str] = StatusCode.INVALID_STATUS_TRANSITION_ERROR
    msg: str = "Invalid status transition: {current} -> {target}"

    current: UserStatus = field(kw_only=True)
    target: UserStatus = field(kw_only=True)
