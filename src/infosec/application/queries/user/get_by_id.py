from typing import override

from infosec.application.common.dto.base import DTO
from infosec.application.common.dto.views.user_full import UserFullView
from infosec.application.errors.base import NotFoundError
from infosec.application.interfaces.auth.identity_provider import IIdentityProvider
from infosec.application.interfaces.common.interactor import Interactor
from infosec.application.interfaces.readers.user import IUserReader
from infosec.domain.entities.user import User, UserId
from infosec.domain.enums.user_role import UserRole


class GetUserByIdRequest(DTO):
    user_id: UserId


class GetUserByIdResponse(DTO):
    user: UserFullView


class GetUserById(Interactor[GetUserByIdRequest, GetUserByIdResponse]):
    def __init__(
        self,
        user_reader: IUserReader,
        identity_provider: IIdentityProvider,
    ) -> None:
        self._user_reader: IUserReader = user_reader
        self._idp: IIdentityProvider = identity_provider

    @override
    async def execute(self, request: GetUserByIdRequest) -> GetUserByIdResponse:
        actor: User = await self._idp.get_current_user()
        self._check_access(actor, request.user_id)

        user: UserFullView | None = await self._user_reader.find_by_id(request.user_id)
        if user is None:
            raise NotFoundError(entity="User", uid=request.user_id)

        return GetUserByIdResponse(user=user)

    def _check_access(self, actor: User, target_user_id: UserId) -> None:
        is_admin: bool = UserRole.ADMIN in actor.role
        is_self: bool = actor.id == target_user_id

        if not (is_admin or is_self):
            raise NotFoundError(entity="User", uid=target_user_id)
