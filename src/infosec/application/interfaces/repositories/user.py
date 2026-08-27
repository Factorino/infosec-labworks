from abc import abstractmethod
from typing import Protocol

from infosec.domain.entities.user import User, UserId
from infosec.domain.value_objects.username import Username


class IUserRepository(Protocol):
    @abstractmethod
    async def find_by_id(self, user_id: UserId) -> User | None: ...

    @abstractmethod
    async def find_by_username(self, username: Username) -> User | None: ...

    @abstractmethod
    async def add(self, user: User) -> None: ...

    @abstractmethod
    async def update(self, user: User) -> None: ...

    @abstractmethod
    async def delete(self, user: User) -> None: ...
