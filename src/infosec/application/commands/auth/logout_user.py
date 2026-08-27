from typing import override

from infosec.application.common.dto.base import DTO
from infosec.application.errors.auth import AccessDeniedError
from infosec.application.interfaces.auth.identity_provider import IIdentityProvider
from infosec.application.interfaces.auth.session_provider import (
    ISessionProvider,
    Session,
    SessionId,
)
from infosec.application.interfaces.common.interactor import Interactor
from infosec.domain.entities.user import User, UserId


class LogoutUserRequest(DTO):
    session_id: SessionId


class LogoutUser(Interactor[LogoutUserRequest, None]):
    def __init__(
        self,
        session_provider: ISessionProvider,
        identity_provider: IIdentityProvider,
    ) -> None:
        self._session_provider: ISessionProvider = session_provider
        self._idp: IIdentityProvider = identity_provider

    @override
    async def execute(self, request: LogoutUserRequest) -> None:
        actor: User = await self._idp.get_current_user()
        session: Session = await self._session_provider.get_by_id(request.session_id)
        self._check_access(actor, session.user_id)
        await self._session_provider.revoke(request.session_id)

    def _check_access(self, actor: User, target_user_id: UserId) -> None:
        if actor.id != target_user_id:
            raise AccessDeniedError(
                reason="you don't have permission to revoke another user's session"
            )
