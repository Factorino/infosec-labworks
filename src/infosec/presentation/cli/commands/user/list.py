from typing import override

from pydantic import BaseModel, ConfigDict

from infosec.application.common.dto.query.pagination import Pagination
from infosec.application.common.dto.views.user_full import UserFullView
from infosec.application.queries.user.search import SearchUsers, SearchUsersRequest
from infosec.presentation.cli.commands.base import CliCommand


class ListUsersRequest(BaseModel):
    model_config = ConfigDict(frozen=True)

    page: int = 1
    page_size: int = 25


class ListUsersResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    users: list[UserFullView]
    total: int
    page: int
    total_pages: int


class ListUsers(CliCommand[ListUsersRequest, ListUsersResponse]):
    def __init__(self, search_users: SearchUsers) -> None:
        self._search_users: SearchUsers = search_users

    @override
    async def execute(self, request: ListUsersRequest) -> ListUsersResponse:
        response = await self._search_users.execute(
            SearchUsersRequest(
                pagination=Pagination(page=request.page, page_size=request.page_size),
            )
        )
        page = response.result

        return ListUsersResponse(
            users=page.data,
            total=page.meta.total,
            page=page.meta.page,
            total_pages=page.meta.total_pages,
        )
