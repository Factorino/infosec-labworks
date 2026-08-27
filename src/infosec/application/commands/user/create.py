from typing import override
from uuid import uuid4

from infosec.application.common.dto.base import DTO
from infosec.application.common.dto.views.user import UserView
from infosec.application.errors.auth import AccessDeniedError
from infosec.application.errors.base import AlreadyExistsError
from infosec.application.interfaces.auth.identity_provider import IIdentityProvider
from infosec.application.interfaces.auth.password_hasher import IPasswordHasher
from infosec.application.interfaces.common.interactor import Interactor
from infosec.application.interfaces.common.transaction_manager import AbstractTransactionManager
from infosec.application.interfaces.repositories.user import IUserRepository
from infosec.domain.entities.user import User, UserId
from infosec.domain.enums.user_role import UserRole
from infosec.domain.value_objects.password import Password, PasswordHash
from infosec.domain.value_objects.username import Username


class CreateUserRequest(DTO):
    username: str


class CreateUserResponse(DTO):
    user: UserView


class CreateUser(Interactor[CreateUserRequest, CreateUserResponse]):
    def __init__(
        self,
        user_repository: IUserRepository,
        password_hasher: IPasswordHasher,
        transaction_manager: AbstractTransactionManager,
        identity_provider: IIdentityProvider,
    ) -> None:
        self._user_repo: IUserRepository = user_repository
        self._pwd_hasher: IPasswordHasher = password_hasher
        self._uow: AbstractTransactionManager = transaction_manager
        self._idp: IIdentityProvider = identity_provider

    @override
    async def execute(self, request: CreateUserRequest) -> CreateUserResponse:
        actor: User = await self._idp.get_current_user()
        self._check_access(actor)

        username = Username(value=request.username)
        empty_hash: PasswordHash = self._pwd_hasher.hash(Password(""))
        user = User(
            id=UserId(uuid4()),
            username=username,
            password_hash=empty_hash,
        )

        await self._ensure_constraints(user)
        await self._user_repo.add(user)
        await self._uow.commit()

        return CreateUserResponse(user=UserView.from_domain(user))

    async def _ensure_constraints(self, user: User) -> None:
        existing: User | None = await self._user_repo.find_by_username(user.username)
        if existing is not None:
            raise AlreadyExistsError(entity=f"User with username '{user.username.value}'")

    def _check_access(self, actor: User) -> None:
        if UserRole.ADMIN not in actor.role:
            raise AccessDeniedError(reason="you don't have permission to create users")
