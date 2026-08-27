from dishka import BaseScope, Provider, Scope, provide

from infosec.application.commands.auth.change_password import ChangePassword
from infosec.application.commands.auth.change_password_with_token import (
    ChangePasswordWithToken,
)
from infosec.application.commands.auth.login_user import LoginUser
from infosec.application.commands.auth.logout_user import LogoutUser
from infosec.application.commands.auth.revoke_all_sessions import RevokeAllSessions
from infosec.application.commands.auth.revoke_session import RevokeSession
from infosec.application.commands.system.bootstrap_admin import BootstrapAdmin
from infosec.application.commands.user.block import BlockUser
from infosec.application.commands.user.create import CreateUser
from infosec.application.commands.user.delete import DeleteUser
from infosec.application.commands.user.unblock import UnblockUser
from infosec.application.commands.user.update_password_policy import UpdatePasswordPolicy
from infosec.application.interfaces.auth.identity_provider import IIdentityProvider
from infosec.application.interfaces.auth.password_hasher import IPasswordHasher
from infosec.application.interfaces.auth.rate_limiter import UsernameRateLimiter
from infosec.application.interfaces.auth.reset_token_provider import IResetTokenProvider
from infosec.application.interfaces.auth.session_provider import ISessionProvider
from infosec.application.interfaces.common.transaction_manager import AbstractTransactionManager
from infosec.application.interfaces.readers.user import IUserReader
from infosec.application.interfaces.repositories.user import IUserRepository
from infosec.application.queries.session.get_user_sessions import GetUserSessions
from infosec.application.queries.user.get_by_id import GetUserById
from infosec.application.queries.user.get_current import GetCurrentUser
from infosec.application.queries.user.search import SearchUsers
from infosec.application.services.rate_limiter import LoginRateLimiter
from infosec.domain.services.password_policy_service import PasswordPolicyService


class InteractorsProvider(Provider):
    scope: BaseScope | None = Scope.REQUEST

    @provide
    def bootstrap_admin(
        self,
        user_repository: IUserRepository,
        password_hasher: IPasswordHasher,
        transaction_manager: AbstractTransactionManager,
    ) -> BootstrapAdmin:
        return BootstrapAdmin(user_repository, password_hasher, transaction_manager)

    @provide
    def create_user(
        self,
        user_repository: IUserRepository,
        password_hasher: IPasswordHasher,
        transaction_manager: AbstractTransactionManager,
        identity_provider: IIdentityProvider,
    ) -> CreateUser:
        return CreateUser(user_repository, password_hasher, transaction_manager, identity_provider)

    @provide
    def delete_user(
        self,
        user_repository: IUserRepository,
        session_provider: ISessionProvider,
        transaction_manager: AbstractTransactionManager,
        identity_provider: IIdentityProvider,
    ) -> DeleteUser:
        return DeleteUser(
            user_repository, session_provider, transaction_manager, identity_provider
        )

    @provide
    def block_user(
        self,
        user_repository: IUserRepository,
        session_provider: ISessionProvider,
        transaction_manager: AbstractTransactionManager,
        identity_provider: IIdentityProvider,
    ) -> BlockUser:
        return BlockUser(user_repository, session_provider, transaction_manager, identity_provider)

    @provide
    def unblock_user(
        self,
        user_repository: IUserRepository,
        transaction_manager: AbstractTransactionManager,
        identity_provider: IIdentityProvider,
    ) -> UnblockUser:
        return UnblockUser(user_repository, transaction_manager, identity_provider)

    @provide
    def update_password_policy(
        self,
        user_repository: IUserRepository,
        transaction_manager: AbstractTransactionManager,
        identity_provider: IIdentityProvider,
    ) -> UpdatePasswordPolicy:
        return UpdatePasswordPolicy(user_repository, transaction_manager, identity_provider)

    @provide
    def get_user_by_id(
        self,
        user_reader: IUserReader,
        identity_provider: IIdentityProvider,
    ) -> GetUserById:
        return GetUserById(user_reader, identity_provider)

    @provide
    def get_current_user(
        self,
        identity_provider: IIdentityProvider,
    ) -> GetCurrentUser:
        return GetCurrentUser(identity_provider)

    @provide
    def search_users(
        self,
        user_reader: IUserReader,
        identity_provider: IIdentityProvider,
    ) -> SearchUsers:
        return SearchUsers(user_reader, identity_provider)

    @provide
    def get_user_sessions(
        self,
        session_provider: ISessionProvider,
        identity_provider: IIdentityProvider,
    ) -> GetUserSessions:
        return GetUserSessions(session_provider, identity_provider)

    @provide
    def login_user(
        self,
        user_repository: IUserRepository,
        password_hasher: IPasswordHasher,
        session_provider: ISessionProvider,
        reset_token_provider: IResetTokenProvider,
        rate_limiter: LoginRateLimiter,
    ) -> LoginUser:
        return LoginUser(
            user_repository,
            password_hasher,
            session_provider,
            reset_token_provider,
            rate_limiter,
        )

    @provide
    def logout_user(
        self,
        session_provider: ISessionProvider,
        identity_provider: IIdentityProvider,
    ) -> LogoutUser:
        return LogoutUser(session_provider, identity_provider)

    @provide
    def change_password(
        self,
        user_repository: IUserRepository,
        password_hasher: IPasswordHasher,
        session_provider: ISessionProvider,
        username_rate_limiter: UsernameRateLimiter,
        policy_service: PasswordPolicyService,
        transaction_manager: AbstractTransactionManager,
        identity_provider: IIdentityProvider,
    ) -> ChangePassword:
        return ChangePassword(
            user_repository,
            password_hasher,
            session_provider,
            username_rate_limiter,
            policy_service,
            transaction_manager,
            identity_provider,
        )

    @provide
    def change_password_with_token(
        self,
        user_repository: IUserRepository,
        password_hasher: IPasswordHasher,
        session_provider: ISessionProvider,
        reset_token_provider: IResetTokenProvider,
        username_rate_limiter: UsernameRateLimiter,
        policy_service: PasswordPolicyService,
        transaction_manager: AbstractTransactionManager,
    ) -> ChangePasswordWithToken:
        return ChangePasswordWithToken(
            user_repository,
            password_hasher,
            session_provider,
            reset_token_provider,
            username_rate_limiter,
            policy_service,
            transaction_manager,
        )

    @provide
    def revoke_session(
        self,
        session_provider: ISessionProvider,
        identity_provider: IIdentityProvider,
    ) -> RevokeSession:
        return RevokeSession(session_provider, identity_provider)

    @provide
    def revoke_all_sessions(
        self,
        session_provider: ISessionProvider,
        identity_provider: IIdentityProvider,
    ) -> RevokeAllSessions:
        return RevokeAllSessions(session_provider, identity_provider)
