from collections.abc import Callable, Mapping
from enum import StrEnum
from types import MappingProxyType
from typing import Any, ClassVar, override

from adaptix import P
from adaptix.conversion import get_converter, link_function
from sqlalchemy.orm import InstrumentedAttribute

from infosec.application.common.dto.query.filter import Filter
from infosec.application.common.dto.query.pagination import (
    DEFAULT_PAGINATION,
    Page,
    Pagination,
)
from infosec.application.common.dto.query.sort import Sort
from infosec.application.common.dto.views.user_full import PasswordPolicyView, UserFullView
from infosec.application.interfaces.readers.user import (
    IUserReader,
    UserFilterField,
    UserSortField,
)
from infosec.domain.entities.user import UserId
from infosec.infrastructure.database.models.base import BaseORM
from infosec.infrastructure.database.models.user import UserORM
from infosec.infrastructure.database.readers.base import SAAbstractReader


_to_domain: Callable[[UserORM], UserFullView] = get_converter(
    UserORM,
    UserFullView,
    recipe=[
        link_function(
            lambda orm: PasswordPolicyView(
                min_length=orm.password_policy_min_length,
                expires_months=orm.password_policy_expires_months,
                restrictions_enabled=orm.password_policy_restrictions_enabled,
            ),
            P[UserFullView].password_policy,
        ),
    ],
)


class SAUserReader(SAAbstractReader[UserFullView, UserORM], IUserReader):
    _model: ClassVar[type[BaseORM]] = UserORM

    _filter_map: ClassVar[Mapping[StrEnum, InstrumentedAttribute[Any]]] = MappingProxyType(
        {
            UserFilterField.USERNAME: UserORM.username,
            UserFilterField.ROLE: UserORM.role,
            UserFilterField.STATUS: UserORM.status,
            UserFilterField.PASSWORD_CHANGED_AT: UserORM.password_changed_at,
        }
    )

    _sort_map: ClassVar[Mapping[StrEnum, InstrumentedAttribute[Any]]] = MappingProxyType(
        {
            UserSortField.USERNAME: UserORM.username,
            UserSortField.ROLE: UserORM.role,
            UserSortField.STATUS: UserORM.status,
            UserSortField.PASSWORD_CHANGED_AT: UserORM.password_changed_at,
        }
    )

    @override
    async def find_by_id(self, id: UserId) -> UserFullView | None:
        return await self._find(UserORM.id == id)

    @override
    async def search(
        self,
        filter: Filter[UserFilterField] | None = None,
        sort: Sort[UserSortField] | None = None,
        pagination: Pagination = DEFAULT_PAGINATION,
    ) -> Page[UserFullView]:
        return await self._search(filter, sort, pagination)

    @override
    def _to_domain(self, orm_obj: UserORM) -> UserFullView:
        return _to_domain(orm_obj)
