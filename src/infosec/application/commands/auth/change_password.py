from typing import override

from infosec.application.common.dto.base import DTO
from infosec.application.errors.auth import AccessDeniedError, UserBlockedError
from infosec.application.errors.base import NotFoundError
from infosec.application.interfaces.auth.identity_provider import IIdentityProvider
from infosec.application.interfaces.auth.password_hasher import IPasswordHasher
from infosec.application.interfaces.auth.rate_limiter import UsernameRateLimiter
from infosec.application.interfaces.auth.session_provider import ISessionProvider
from infosec.application.interfaces.common.interactor import Interactor
from infosec.application.interfaces.common.transaction_manager import AbstractTransactionManager
from infosec.application.interfaces.repositories.user import IUserRepository
from infosec.domain.entities.user import User, UserId
from infosec.domain.enums.user_role import UserRole
from infosec.domain.enums.user_status import UserStatus
from infosec.domain.errors.base import ValidationError
from infosec.domain.services.password_policy_service import PasswordPolicyService
from infosec.domain.value_objects.password import Password, PasswordHash


class ChangePasswordData(DTO):
    old_password: str | None
    new_password: str


class ChangePasswordRequest(ChangePasswordData):
    user_id: UserId


class ChangePassword(Interactor[ChangePasswordRequest, None]):
    def __init__(
        self,
        user_repository: IUserRepository,
        password_hasher: IPasswordHasher,
        session_provider: ISessionProvider,
        username_rate_limiter: UsernameRateLimiter,
        policy_service: PasswordPolicyService,
        transaction_manager: AbstractTransactionManager,
        identity_provider: IIdentityProvider,
    ) -> None:
        self._user_repo: IUserRepository = user_repository
        self._pwd_hasher: IPasswordHasher = password_hasher
        self._session_provider: ISessionProvider = session_provider
        self._username_rate_limiter: UsernameRateLimiter = username_rate_limiter
        self._policy_service: PasswordPolicyService = policy_service
        self._uow: AbstractTransactionManager = transaction_manager
        self._idp: IIdentityProvider = identity_provider

    @override
    async def execute(self, request: ChangePasswordRequest) -> None:
        actor: User = await self._idp.get_current_user()

        is_admin: bool = UserRole.ADMIN in actor.role
        is_self: bool = actor.id == request.user_id
        self._check_access(is_admin=is_admin, is_self=is_self)

        user: User | None = await self._user_repo.find_by_id(request.user_id)
        if user is None:
            raise NotFoundError(entity="User", uid=request.user_id)

        if user.status == UserStatus.BLOCKED:
            raise UserBlockedError(reason="its password cannot be changed")

        if is_self or not is_admin:
            self._verify_old_password(user, request.old_password)

        new_password: Password = Password(request.new_password)
        if self._pwd_hasher.verify(new_password, user.password_hash):
            raise ValidationError(
                field="new_password",
                reason="must differ from the current password",
            )

        self._policy_service.validate(new_password, user.password_policy)
        new_password_hash: PasswordHash = self._pwd_hasher.hash(new_password)

        user.change_password(new_password_hash)
        await self._user_repo.update(user)
        await self._session_provider.revoke_all(user.id)
        await self._uow.commit()

        await self._username_rate_limiter.reset(user.username.value)

    def _verify_old_password(self, user: User, old_password_raw: str | None) -> None:
        if old_password_raw is None:
            raise AccessDeniedError(reason="the old password is required")

        old_password: Password = Password(old_password_raw)
        if not self._pwd_hasher.verify(old_password, user.password_hash):
            raise AccessDeniedError(reason="the old password is incorrect")

    def _check_access(self, is_admin: bool, is_self: bool) -> None:
        if not (is_admin or is_self):
            raise AccessDeniedError(
                reason="you don't have permission to change another user's password"
            )
