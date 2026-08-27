from abc import abstractmethod
from typing import Protocol

from infosec.domain.entities.user import User


class IIdentityProvider(Protocol):
    @abstractmethod
    async def get_current_user(self) -> User: ...
