from abc import abstractmethod
from typing import Protocol

from infosec.domain.value_objects.password import Password, PasswordHash


class IPasswordHasher(Protocol):
    @abstractmethod
    def hash(self, password: Password) -> PasswordHash: ...

    @abstractmethod
    def verify(self, plain: Password, hashed: PasswordHash) -> bool: ...
