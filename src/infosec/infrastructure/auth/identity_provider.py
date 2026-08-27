from typing import override

from infosec.application.errors.auth import InvalidSessionError, UserBlockedError
from infosec.application.interfaces.auth.identity_provider import IIdentityProvider
from infosec.application.interfaces.auth.session_provider import (
    ISessionProvider,
    Session,
    SessionId,
)
from infosec.application.interfaces.repositories.user import IUserRepository
from infosec.domain.entities.user import User
from infosec.domain.enums.user_status import UserStatus


class IdentityProvider(IIdentityProvider):
    def __init__(
        self,
        session_id: SessionId,
        session_provider: ISessionProvider,
        user_repository: IUserRepository,
    ) -> None:
        self._session_id: SessionId = session_id
        self._session_provider: ISessionProvider = session_provider
        self._user_repository: IUserRepository = user_repository
        self._cached_user: User | None = None

    @override
    async def get_current_user(self) -> User:
        if self._cached_user is not None:
            return self._cached_user

        user: User = await self._get_user_from_token()
        self._cached_user = user
        return user

    async def _get_user_from_token(self) -> User:
        session: Session = await self._session_provider.get_by_id(self._session_id)

        user: User | None = await self._user_repository.find_by_id(session.user_id)
        if user is None:
            await self._session_provider.revoke(self._session_id)
            raise InvalidSessionError(reason="it refers to a user that no longer exists")

        if user.status == UserStatus.BLOCKED:
            await self._session_provider.revoke(self._session_id)
            raise UserBlockedError(reason="its sessions are no longer valid")

        return user
