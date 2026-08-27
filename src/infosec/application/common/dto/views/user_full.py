from datetime import datetime
from typing import Self

from infosec.application.common.dto.base import DTO
from infosec.domain.entities.user import User, UserId
from infosec.domain.enums.user_role import UserRole
from infosec.domain.enums.user_status import UserStatus
from infosec.domain.value_objects.password import PasswordPolicy


class PasswordPolicyView(DTO):
    min_length: int
    expires_months: int
    restrictions_enabled: bool

    @classmethod
    def from_domain(cls, domain: PasswordPolicy) -> Self:
        return cls(
            min_length=domain.min_length,
            expires_months=domain.expires_months,
            restrictions_enabled=domain.restrictions_enabled,
        )


class UserFullView(DTO):
    id: UserId
    username: str
    role: UserRole
    status: UserStatus
    password_changed_at: datetime | None
    password_policy: PasswordPolicyView

    @classmethod
    def from_domain(cls, domain: User) -> Self:
        return cls(
            id=domain.id,
            username=domain.username.value,
            role=domain.role,
            status=domain.status,
            password_changed_at=domain.password_changed_at,
            password_policy=PasswordPolicyView.from_domain(domain.password_policy),
        )
