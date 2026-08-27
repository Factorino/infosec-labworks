from dishka import BaseScope, Provider, Scope, provide
from fastapi import Request

from infosec.application.interfaces.auth.identity_provider import IIdentityProvider
from infosec.application.interfaces.auth.password_hasher import IPasswordHasher
from infosec.application.interfaces.auth.rate_limiter import (
    IPRateLimiter,
    UsernameRateLimiter,
)
from infosec.application.interfaces.auth.reset_token_provider import IResetTokenProvider
from infosec.application.interfaces.auth.session_provider import (
    ISessionProvider,
    SessionId,
)
from infosec.application.interfaces.repositories.user import IUserRepository
from infosec.application.services.rate_limiter import LoginRateLimiter
from infosec.infrastructure.auth.identity_provider import IdentityProvider
from infosec.infrastructure.auth.password_hasher import Md5PasswordHasher
from infosec.infrastructure.auth.rate_limiter import (
    InMemoryIPRateLimiter,
    InMemoryUsernameRateLimiter,
)
from infosec.infrastructure.auth.reset_token_provider import InMemoryResetTokenProvider
from infosec.infrastructure.auth.session_provider import InMemorySessionProvider
from infosec.main.config.auth import AuthConfig
from infosec.presentation.api.dependencies import SESSION_ID_KEY


class AuthProvider(Provider):
    scope: BaseScope | None = Scope.APP

    @provide
    def password_hasher(self) -> IPasswordHasher:
        return Md5PasswordHasher()

    @provide
    def session_provider(self, config: AuthConfig) -> ISessionProvider:
        return InMemorySessionProvider(
            idle_ttl=config.session_provider.idle_ttl,
            absolute_ttl=config.session_provider.absolute_ttl,
        )

    @provide
    def reset_token_provider(self, config: AuthConfig) -> IResetTokenProvider:
        return InMemoryResetTokenProvider(ttl=config.reset_token_provider.ttl)

    @provide
    def username_limiter(self, config: AuthConfig) -> UsernameRateLimiter:
        return InMemoryUsernameRateLimiter(config.rate_limiter.window)

    @provide
    def ip_limiter(self, config: AuthConfig) -> IPRateLimiter:
        return InMemoryIPRateLimiter(config.rate_limiter.window)

    @provide
    def login_rate_limiter(
        self,
        username_limiter: UsernameRateLimiter,
        ip_limiter: IPRateLimiter,
        config: AuthConfig,
    ) -> LoginRateLimiter:
        return LoginRateLimiter(
            username_limiter=username_limiter,
            ip_limiter=ip_limiter,
            max_attempts_by_username=config.rate_limiter.max_attempts_by_username,
            max_attempts_by_ip=config.rate_limiter.max_attempts_by_ip,
        )


class ApiAuthProvider(Provider):
    scope: BaseScope | None = Scope.REQUEST

    @provide
    def session_id(self, request: Request) -> SessionId:
        raw: str = request.headers.get(SESSION_ID_KEY, "")
        return SessionId(raw)

    @provide
    def identity_provider(
        self,
        session_id: SessionId,
        session_provider: ISessionProvider,
        user_repository: IUserRepository,
    ) -> IIdentityProvider:
        return IdentityProvider(
            session_id=session_id,
            session_provider=session_provider,
            user_repository=user_repository,
        )
