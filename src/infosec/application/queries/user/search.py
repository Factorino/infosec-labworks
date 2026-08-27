from typing import override

from infosec.application.common.dto.base import DTO
from infosec.application.common.dto.query.filter import Filter
from infosec.application.common.dto.query.pagination import DEFAULT_PAGINATION, Page, Pagination
from infosec.application.common.dto.query.sort import Sort
from infosec.application.common.dto.views.user_full import UserFullView
from infosec.application.errors.auth import AccessDeniedError
from infosec.application.interfaces.auth.identity_provider import IIdentityProvider
from infosec.application.interfaces.common.interactor import Interactor
from infosec.application.interfaces.readers.user import IUserReader, UserFilterField, UserSortField
from infosec.domain.entities.user import User
from infosec.domain.enums.user_role import UserRole


class SearchUsersRequest(DTO):
    filter: Filter[UserFilterField] | None = None
    sort: Sort[UserSortField] | None = None
    pagination: Pagination = DEFAULT_PAGINATION


class SearchUsersResponse(DTO):
    result: Page[UserFullView]


class SearchUsers(Interactor[SearchUsersRequest, SearchUsersResponse]):
    def __init__(
        self,
        user_reader: IUserReader,
        identity_provider: IIdentityProvider,
    ) -> None:
        self._user_reader: IUserReader = user_reader
        self._idp: IIdentityProvider = identity_provider

    @override
    async def execute(self, request: SearchUsersRequest) -> SearchUsersResponse:
        actor: User = await self._idp.get_current_user()
        self._check_access(actor)

        result: Page[UserFullView] = await self._user_reader.search(
            filter=request.filter,
            sort=request.sort,
            pagination=request.pagination,
        )

        return SearchUsersResponse(result=result)

    def _check_access(self, actor: User) -> None:
        if UserRole.ADMIN not in actor.role:
            raise AccessDeniedError(reason="you don't have permission to read users")
