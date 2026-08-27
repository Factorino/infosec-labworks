from abc import abstractmethod
from typing import Protocol


class IStoreVerifier(Protocol):
    @abstractmethod
    def verify(self, payload: bytes) -> None: ...
