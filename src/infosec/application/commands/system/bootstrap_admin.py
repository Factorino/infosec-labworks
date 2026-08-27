from typing import override
from uuid import uuid4

from infosec.application.common.dto.base import DTO
from infosec.application.common.dto.views.user import UserView
from infosec.application.interfaces.auth.password_hasher import IPasswordHasher
from infosec.application.interfaces.common.interactor import Interactor
from infosec.application.interfaces.common.transaction_manager import AbstractTransactionManager
from infosec.application.interfaces.repositories.user import IUserRepository
from infosec.domain.entities.user import User, UserId
from infosec.domain.enums.user_role import UserRole
from infosec.domain.enums.user_status import UserStatus
from infosec.domain.value_objects.password import Password, PasswordHash
from infosec.domain.value_objects.username import Username


class BootstrapAdminResponse(DTO):
    created: bool
    user: UserView


class BootstrapAdmin(Interactor[None, BootstrapAdminResponse]):
    def __init__(
        self,
        user_repository: IUserRepository,
        password_hasher: IPasswordHasher,
        transaction_manager: AbstractTransactionManager,
    ) -> None:
        self._user_repo: IUserRepository = user_repository
        self._pwd_hasher: IPasswordHasher = password_hasher
        self._uow: AbstractTransactionManager = transaction_manager

    @override
    async def execute(self, request: None = None) -> BootstrapAdminResponse:
        username: Username = Username.admin()

        existing: User | None = await self._user_repo.find_by_username(username)
        if existing is not None:
            return BootstrapAdminResponse(created=False, user=UserView.from_domain(existing))

        empty_hash: PasswordHash = self._pwd_hasher.hash(Password(""))
        admin = User(
            id=UserId(uuid4()),
            username=username,
            password_hash=empty_hash,
            role=UserRole.ADMIN,
            status=UserStatus.PENDING,
        )

        await self._user_repo.add(admin)
        await self._uow.commit()

        return BootstrapAdminResponse(created=True, user=UserView.from_domain(admin))
