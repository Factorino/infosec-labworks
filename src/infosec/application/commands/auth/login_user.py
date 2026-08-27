from typing import TYPE_CHECKING, override

from infosec.application.common.dto.base import DTO
from infosec.application.common.dto.views.user import UserView
from infosec.application.errors.auth import (
    InvalidCredentialsError,
    PasswordChangeRequiredError,
    TooManyAttemptsError,
    UserBlockedError,
)
from infosec.application.interfaces.auth.password_hasher import IPasswordHasher
from infosec.application.interfaces.auth.reset_token_provider import (
    IResetTokenProvider,
    ResetTokenData,
    ResetTokenPayload,
)
from infosec.application.interfaces.auth.session_provider import (
    ISessionProvider,
    Session,
    SessionPayload,
)
from infosec.application.interfaces.common.interactor import Interactor
from infosec.application.interfaces.repositories.user import IUserRepository
from infosec.application.services.rate_limiter import LoginRateLimiter
from infosec.domain.enums.user_status import UserStatus
from infosec.domain.value_objects.password import Password
from infosec.domain.value_objects.username import Username


if TYPE_CHECKING:
    from infosec.domain.entities.user import User


class LoginUserRequest(DTO):
    username: str
    password: str
    device_name: str | None = None
    ip_address: str | None = None


class LoginUserResponse(DTO):
    session: Session
    user: UserView


class LoginUser(Interactor[LoginUserRequest, LoginUserResponse]):
    def __init__(
        self,
        user_repository: IUserRepository,
        password_hasher: IPasswordHasher,
        session_provider: ISessionProvider,
        reset_token_provider: IResetTokenProvider,
        rate_limiter: LoginRateLimiter,
    ) -> None:
        self._user_repo: IUserRepository = user_repository
        self._pwd_hasher: IPasswordHasher = password_hasher
        self._session_provider: ISessionProvider = session_provider
        self._reset_token_provider: IResetTokenProvider = reset_token_provider
        self._rate_limiter: LoginRateLimiter = rate_limiter

    @override
    async def execute(self, request: LoginUserRequest) -> LoginUserResponse:
        invalid_credentials_error = InvalidCredentialsError()
        username: Username = Username.from_raw(value=request.username)

        if await self._rate_limiter.is_blocked(username.value, request.ip_address):
            raise TooManyAttemptsError

        user: User | None = await self._user_repo.find_by_username(username)
        if user is None:
            await self._rate_limiter.record_failure(username.value, request.ip_address)
            raise invalid_credentials_error

        password: Password = Password(request.password)
        if not self._pwd_hasher.verify(password, user.password_hash):
            await self._rate_limiter.record_failure(username.value, request.ip_address)
            raise invalid_credentials_error

        if user.status == UserStatus.BLOCKED:
            raise UserBlockedError(reason="sign-in is not permitted")

        await self._rate_limiter.record_success(username.value)

        if user.status == UserStatus.PENDING or user.is_password_expired():
            token_payload = ResetTokenPayload(user_id=user.id)
            token_data: ResetTokenData = await self._reset_token_provider.issue(token_payload)
            raise PasswordChangeRequiredError(token=token_data.token)

        session_payload = SessionPayload(
            user_id=user.id,
            device_name=request.device_name,
            ip_address=request.ip_address,
        )
        session: Session = await self._session_provider.issue(session_payload)

        return LoginUserResponse(
            session=session,
            user=UserView.from_domain(user),
        )
