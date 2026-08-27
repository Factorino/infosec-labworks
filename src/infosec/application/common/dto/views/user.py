from typing import Self

from infosec.application.common.dto.base import DTO
from infosec.domain.entities.user import User, UserId
from infosec.domain.enums.user_role import UserRole
from infosec.domain.enums.user_status import UserStatus


class UserView(DTO):
    id: UserId
    username: str
    role: UserRole
    status: UserStatus

    @classmethod
    def from_domain(cls, domain: User) -> Self:
        return cls(
            id=domain.id,
            username=domain.username.value,
            role=domain.role,
            status=domain.status,
        )
