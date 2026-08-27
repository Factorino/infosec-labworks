from typing import TYPE_CHECKING, override

from infosec.application.common.dto.base import DTO
from infosec.application.common.dto.views.user_full import UserFullView
from infosec.application.interfaces.auth.identity_provider import IIdentityProvider
from infosec.application.interfaces.common.interactor import Interactor


if TYPE_CHECKING:
    from infosec.domain.entities.user import User


class GetCurrentUserResponse(DTO):
    user: UserFullView


class GetCurrentUser(Interactor[None, GetCurrentUserResponse]):
    def __init__(self, identity_provider: IIdentityProvider) -> None:
        self._idp: IIdentityProvider = identity_provider

    @override
    async def execute(self, request: None = None) -> GetCurrentUserResponse:
        user: User = await self._idp.get_current_user()
        return GetCurrentUserResponse(user=UserFullView.from_domain(user))
