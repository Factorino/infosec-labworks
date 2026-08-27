from typing import TYPE_CHECKING, override

from infosec.application.common.dto.base import DTO
from infosec.application.common.dto.views.user import UserView
from infosec.application.errors.auth import UserBlockedError
from infosec.application.errors.base import NotFoundError
from infosec.application.interfaces.auth.password_hasher import IPasswordHasher
from infosec.application.interfaces.auth.rate_limiter import UsernameRateLimiter
from infosec.application.interfaces.auth.reset_token_provider import (
    IResetTokenProvider,
    ResetToken,
    ResetTokenData,
)
from infosec.application.interfaces.auth.session_provider import (
    ISessionProvider,
    Session,
    SessionPayload,
)
from infosec.application.interfaces.common.interactor import Interactor
from infosec.application.interfaces.common.transaction_manager import AbstractTransactionManager
from infosec.application.interfaces.repositories.user import IUserRepository
from infosec.domain.enums.user_status import UserStatus
from infosec.domain.errors.base import ValidationError
from infosec.domain.services.password_policy_service import PasswordPolicyService
from infosec.domain.value_objects.password import Password, PasswordHash


if TYPE_CHECKING:
    from infosec.domain.entities.user import User


class ChangePasswordWithTokenRequest(DTO):
    token: ResetToken
    new_password: str
    device_name: str | None = None
    ip_address: str | None = None


class ChangePasswordWithTokenResponse(DTO):
    session: Session
    user: UserView


class ChangePasswordWithToken(
    Interactor[ChangePasswordWithTokenRequest, ChangePasswordWithTokenResponse]
):
    def __init__(
        self,
        user_repository: IUserRepository,
        password_hasher: IPasswordHasher,
        session_provider: ISessionProvider,
        reset_token_provider: IResetTokenProvider,
        username_rate_limiter: UsernameRateLimiter,
        policy_service: PasswordPolicyService,
        transaction_manager: AbstractTransactionManager,
    ) -> None:
        self._user_repo: IUserRepository = user_repository
        self._pwd_hasher: IPasswordHasher = password_hasher
        self._session_provider: ISessionProvider = session_provider
        self._reset_token_provider: IResetTokenProvider = reset_token_provider
        self._username_rate_limiter: UsernameRateLimiter = username_rate_limiter
        self._policy_service: PasswordPolicyService = policy_service
        self._uow: AbstractTransactionManager = transaction_manager

    @override
    async def execute(
        self, request: ChangePasswordWithTokenRequest
    ) -> ChangePasswordWithTokenResponse:
        token_data: ResetTokenData = await self._reset_token_provider.get_by_token(request.token)

        user: User | None = await self._user_repo.find_by_id(token_data.user_id)
        if user is None:
            await self._reset_token_provider.revoke(request.token)
            raise NotFoundError(entity="User", uid=token_data.user_id)

        if user.status == UserStatus.BLOCKED:
            await self._reset_token_provider.revoke(request.token)
            raise UserBlockedError(reason="its password cannot be reset")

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

        await self._reset_token_provider.revoke(request.token)
        await self._username_rate_limiter.reset(user.username.value)

        session_payload = SessionPayload(
            user_id=user.id,
            device_name=request.device_name,
            ip_address=request.ip_address,
        )
        session: Session = await self._session_provider.issue(session_payload)

        return ChangePasswordWithTokenResponse(
            session=session,
            user=UserView.from_domain(user),
        )
