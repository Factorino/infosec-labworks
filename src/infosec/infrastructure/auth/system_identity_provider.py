from typing import override

from infosec.application.errors.base import NotFoundError
from infosec.application.interfaces.auth.identity_provider import IIdentityProvider
from infosec.application.interfaces.repositories.user import IUserRepository
from infosec.domain.entities.user import User
from infosec.domain.value_objects.username import Username


class SystemIdentityProvider(IIdentityProvider):
    def __init__(self, user_repository: IUserRepository) -> None:
        self._user_repository: IUserRepository = user_repository
        self._cached_user: User | None = None

    @override
    async def get_current_user(self) -> User:
        if self._cached_user is not None:
            return self._cached_user

        username: Username = Username.admin()
        admin: User | None = await self._user_repository.find_by_username(username)
        if admin is None:
            raise NotFoundError(entity="User", uid=username.value)

        self._cached_user = admin
        return admin
