from dataclasses import field
from datetime import UTC, datetime
from typing import NewType
from uuid import UUID

from infosec.domain.entities.base import Entity, entity
from infosec.domain.enums.user_role import UserRole
from infosec.domain.enums.user_status import UserStatus
from infosec.domain.errors.user import InvalidStatusTransitionError
from infosec.domain.value_objects.password import PasswordHash, PasswordPolicy
from infosec.domain.value_objects.username import Username


_ALLOWED_TRANSITIONS: frozenset[tuple[UserStatus, UserStatus]] = frozenset(
    {
        (UserStatus.PENDING, UserStatus.ACTIVE),
        (UserStatus.PENDING, UserStatus.BLOCKED),
        (UserStatus.ACTIVE, UserStatus.BLOCKED),
        (UserStatus.BLOCKED, UserStatus.ACTIVE),
    }
)


UserId = NewType("UserId", UUID)


@entity
class User(Entity[UserId]):
    username: Username
    password_hash: PasswordHash = field(repr=False)
    role: UserRole = UserRole.USER
    status: UserStatus = UserStatus.PENDING
    password_policy: PasswordPolicy = field(default_factory=PasswordPolicy)
    password_changed_at: datetime | None = None

    def change_password(self, new_hash: PasswordHash) -> None:
        self.password_hash = new_hash
        self.password_changed_at = datetime.now(tz=UTC)
        if self.status == UserStatus.PENDING:
            self._set_status(UserStatus.ACTIVE)

    def block(self) -> None:
        self._set_status(UserStatus.BLOCKED)

    def unblock(self) -> None:
        self._set_status(UserStatus.ACTIVE)

    def update_policy(self, policy: PasswordPolicy) -> None:
        self.password_policy = policy

    def is_password_expired(self) -> bool:
        if self.password_policy.expires_months == 0:
            return False

        if self.password_changed_at is None:
            return True

        now: datetime = datetime.now(tz=UTC)
        changed_at: datetime = self.password_changed_at
        elapsed_months: int = (now.year - changed_at.year) * 12 + (now.month - changed_at.month)
        if now.day < changed_at.day:
            elapsed_months -= 1

        return elapsed_months >= self.password_policy.expires_months

    def _set_status(self, new_status: UserStatus) -> None:
        if (self.status, new_status) not in _ALLOWED_TRANSITIONS:
            raise InvalidStatusTransitionError(current=self.status, target=new_status)
        self.status = new_status
