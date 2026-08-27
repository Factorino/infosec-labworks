from collections.abc import Callable
from typing import override

from adaptix import P
from adaptix.conversion import get_converter, link, link_function
from sqlalchemy import Result, Select, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from infosec.application.interfaces.repositories.user import IUserRepository
from infosec.domain.entities.user import User, UserId
from infosec.domain.value_objects.password import PasswordPolicy
from infosec.domain.value_objects.username import Username
from infosec.infrastructure.database.common.exception_handler import (
    handle_sqlalchemy_error,
    handle_sqlalchemy_errors,
)
from infosec.infrastructure.database.models import UserORM


_to_orm: Callable[[User], UserORM] = get_converter(
    User,
    UserORM,
    recipe=[
        link(P[User].username, P[UserORM].username, coercer=lambda u: u.value),
        link_function(
            lambda user: user.password_policy.min_length,
            P[UserORM].password_policy_min_length,
        ),
        link_function(
            lambda user: user.password_policy.expires_months,
            P[UserORM].password_policy_expires_months,
        ),
        link_function(
            lambda user: user.password_policy.restrictions_enabled,
            P[UserORM].password_policy_restrictions_enabled,
        ),
    ],
)

_to_domain: Callable[[UserORM], User] = get_converter(
    UserORM,
    User,
    recipe=[
        link(P[UserORM].username, P[User].username, coercer=Username.from_raw),
        link_function(
            lambda orm: PasswordPolicy(
                min_length=orm.password_policy_min_length,
                expires_months=orm.password_policy_expires_months,
                restrictions_enabled=orm.password_policy_restrictions_enabled,
            ),
            P[User].password_policy,
        ),
    ],
)


class SAUserRepository(IUserRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session: AsyncSession = session

    @override
    async def find_by_id(self, user_id: UserId) -> User | None:
        query: Select[tuple[UserORM]] = select(UserORM).where(UserORM.id == user_id)
        result: Result[tuple[UserORM]] = await self._execute(query)
        orm_obj: UserORM | None = result.scalars().first()
        return _to_domain(orm_obj) if orm_obj else None

    @override
    async def find_by_username(self, username: Username) -> User | None:
        query: Select[tuple[UserORM]] = select(UserORM).where(UserORM.username == username.value)
        result: Result[tuple[UserORM]] = await self._execute(query)
        orm_obj: UserORM | None = result.scalars().first()
        return _to_domain(orm_obj) if orm_obj else None

    @override
    @handle_sqlalchemy_errors
    async def add(self, user: User) -> None:
        orm_obj: UserORM = _to_orm(user)
        self._session.add(orm_obj)

    @override
    @handle_sqlalchemy_errors
    async def update(self, user: User) -> None:
        orm_obj: UserORM = _to_orm(user)
        await self._session.merge(orm_obj)

    @override
    @handle_sqlalchemy_errors
    async def delete(self, user: User) -> None:
        orm_obj: UserORM = _to_orm(user)
        merged: UserORM = await self._session.merge(orm_obj)
        await self._session.delete(merged)

    async def _execute[T](self, query: Select[tuple[T]]) -> Result[tuple[T]]:
        try:
            return await self._session.execute(query)
        except SQLAlchemyError as e:
            handle_sqlalchemy_error(e)
