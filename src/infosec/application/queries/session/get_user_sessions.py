from typing import override

from infosec.application.common.dto.base import DTO
from infosec.application.errors.auth import AccessDeniedError
from infosec.application.interfaces.auth.identity_provider import IIdentityProvider
from infosec.application.interfaces.auth.session_provider import ISessionProvider, Session
from infosec.application.interfaces.common.interactor import Interactor
from infosec.domain.entities.user import User, UserId
from infosec.domain.enums.user_role import UserRole


class GetUserSessionsRequest(DTO):
    user_id: UserId


class GetUserSessionsResponse(DTO):
    sessions: list[Session]


class GetUserSessions(Interactor[GetUserSessionsRequest, GetUserSessionsResponse]):
    def __init__(
        self,
        session_provider: ISessionProvider,
        identity_provider: IIdentityProvider,
    ) -> None:
        self._session_provider: ISessionProvider = session_provider
        self._idp: IIdentityProvider = identity_provider

    @override
    async def execute(self, request: GetUserSessionsRequest) -> GetUserSessionsResponse:
        actor: User = await self._idp.get_current_user()
        self._check_access(actor, request.user_id)
        sessions: list[Session] = await self._session_provider.get_user_sessions(request.user_id)
        return GetUserSessionsResponse(sessions=sessions)

    def _check_access(self, actor: User, target_user_id: UserId) -> None:
        is_admin: bool = UserRole.ADMIN in actor.role
        is_self: bool = actor.id == target_user_id

        if not (is_admin or is_self):
            raise AccessDeniedError(
                reason="you don't have permission to view another user's sessions"
            )
