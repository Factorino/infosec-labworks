from datetime import datetime
from typing import Any

from sqlalchemy import UUID, Boolean, Enum, Integer, LargeBinary, String
from sqlalchemy.orm import Mapped, mapped_column

from infosec.domain.entities.user import UserId
from infosec.domain.enums.user_role import UserRole
from infosec.domain.enums.user_status import UserStatus
from infosec.domain.value_objects.password import PasswordHash
from infosec.infrastructure.database.models.base import BaseORM


class UserORM(BaseORM):
    __tablename__: Any = "users"

    id: Mapped[UserId] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
    )

    username: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        unique=True,
        index=True,
    )

    password_hash: Mapped[PasswordHash] = mapped_column(
        LargeBinary,
        nullable=False,
    )

    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole),
        default=UserRole.USER,
        nullable=False,
    )

    status: Mapped[UserStatus] = mapped_column(
        Enum(UserStatus),
        default=UserStatus.PENDING,
        nullable=False,
    )

    password_policy_min_length: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    password_policy_expires_months: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    password_policy_restrictions_enabled: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    password_changed_at: Mapped[datetime | None] = mapped_column(
        nullable=True,
    )
