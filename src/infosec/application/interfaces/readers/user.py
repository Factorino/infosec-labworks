from abc import abstractmethod
from enum import StrEnum
from typing import Protocol

from infosec.application.common.dto.query.filter import Filter
from infosec.application.common.dto.query.pagination import DEFAULT_PAGINATION, Page, Pagination
from infosec.application.common.dto.query.sort import Sort
from infosec.application.common.dto.views.user_full import UserFullView
from infosec.domain.entities.user import UserId


class UserFilterField(StrEnum):
    USERNAME = "username"
    ROLE = "role"
    STATUS = "status"
    PASSWORD_CHANGED_AT = "password_changed_at"  # noqa: S105


class UserSortField(StrEnum):
    USERNAME = "username"
    ROLE = "role"
    STATUS = "status"
    PASSWORD_CHANGED_AT = "password_changed_at"  # noqa: S105


class IUserReader(Protocol):
    @abstractmethod
    async def find_by_id(self, id: UserId) -> UserFullView | None: ...

    @abstractmethod
    async def search(
        self,
        filter: Filter[UserFilterField] | None = None,
        sort: Sort[UserSortField] | None = None,
        pagination: Pagination = DEFAULT_PAGINATION,
    ) -> Page[UserFullView]: ...
