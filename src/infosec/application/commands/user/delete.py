from typing import cast, override

from infosec.application.common.dto.base import DTO
from infosec.application.errors.auth import AccessDeniedError
from infosec.application.errors.base import NotFoundError
from infosec.application.interfaces.auth.identity_provider import IIdentityProvider
from infosec.application.interfaces.auth.session_provider import ISessionProvider
from infosec.application.interfaces.common.interactor import Interactor
from infosec.application.interfaces.common.transaction_manager import AbstractTransactionManager
from infosec.application.interfaces.repositories.user import IUserRepository
from infosec.domain.entities.user import User, UserId
from infosec.domain.enums.user_role import UserRole


class DeleteUserRequest(DTO):
    user_id: UserId


class DeleteUser(Interactor[DeleteUserRequest, None]):
    def __init__(
        self,
        user_repository: IUserRepository,
        session_provider: ISessionProvider,
        transaction_manager: AbstractTransactionManager,
        identity_provider: IIdentityProvider,
    ) -> None:
        self._user_repo: IUserRepository = user_repository
        self._session_provider: ISessionProvider = session_provider
        self._uow: AbstractTransactionManager = transaction_manager
        self._idp: IIdentityProvider = identity_provider

    @override
    async def execute(self, request: DeleteUserRequest) -> None:
        actor: User = await self._idp.get_current_user()
        user: User | None = await self._user_repo.find_by_id(request.user_id)

        self._check_access(actor, user, request.user_id)
        user = cast("User", user)

        await self._session_provider.revoke_all(user.id)
        await self._user_repo.delete(user)
        await self._uow.commit()

    def _check_access(self, actor: User, target_user: User | None, target_user_id: UserId) -> None:
        if UserRole.ADMIN not in actor.role:
            raise AccessDeniedError(reason="you don't have permission to delete users")
        if target_user is None:
            raise NotFoundError(entity="User", uid=target_user_id)
        if actor.id == target_user.id:
            raise AccessDeniedError(reason="you cannot delete yourself")
        if UserRole.ADMIN in target_user.role:
            raise AccessDeniedError(reason="you cannot delete another admin")
