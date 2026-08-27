from abc import abstractmethod
from typing import NewType, Protocol

from infosec.infrastructure.interfaces.crypto.cipher import CipherKey


Passphrase = NewType("Passphrase", str)


class IKeyDeriver(Protocol):
    @abstractmethod
    def derive(self, passphrase: Passphrase) -> CipherKey: ...
