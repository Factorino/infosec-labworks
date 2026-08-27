from typing import cast, override

from infosec.application.common.dto.base import DTO
from infosec.application.errors.auth import AccessDeniedError
from infosec.application.errors.base import NotFoundError
from infosec.application.interfaces.auth.identity_provider import IIdentityProvider
from infosec.application.interfaces.common.interactor import Interactor
from infosec.application.interfaces.common.transaction_manager import AbstractTransactionManager
from infosec.application.interfaces.repositories.user import IUserRepository
from infosec.domain.entities.user import User, UserId
from infosec.domain.enums.user_role import UserRole
from infosec.domain.value_objects.password import PasswordPolicy


class UpdatePasswordPolicyData(DTO):
    min_length: int = 0
    expires_months: int = 0
    restrictions_enabled: bool = False


class UpdatePasswordPolicyRequest(UpdatePasswordPolicyData):
    user_id: UserId


class UpdatePasswordPolicy(Interactor[UpdatePasswordPolicyRequest, None]):
    def __init__(
        self,
        user_repository: IUserRepository,
        transaction_manager: AbstractTransactionManager,
        identity_provider: IIdentityProvider,
    ) -> None:
        self._user_repo: IUserRepository = user_repository
        self._uow: AbstractTransactionManager = transaction_manager
        self._idp: IIdentityProvider = identity_provider

    @override
    async def execute(self, request: UpdatePasswordPolicyRequest) -> None:
        actor: User = await self._idp.get_current_user()
        user: User | None = await self._user_repo.find_by_id(request.user_id)

        self._check_access(actor, user, request.user_id)
        user = cast("User", user)

        new_policy = PasswordPolicy(
            min_length=request.min_length,
            expires_months=request.expires_months,
            restrictions_enabled=request.restrictions_enabled,
        )

        user.update_policy(new_policy)
        await self._user_repo.update(user)
        await self._uow.commit()

    def _check_access(self, actor: User, target_user: User | None, target_user_id: UserId) -> None:
        if UserRole.ADMIN not in actor.role:
            raise AccessDeniedError(reason="you don't have permission to change password policies")
        if target_user is None:
            raise NotFoundError(entity="User", uid=target_user_id)
        if actor.id == target_user.id:
            raise AccessDeniedError(reason="you cannot change your own password policy")
        if UserRole.ADMIN in target_user.role:
            raise AccessDeniedError(reason="you cannot change another admin's password policy")
