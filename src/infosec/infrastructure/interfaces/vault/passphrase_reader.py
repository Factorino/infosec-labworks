from abc import abstractmethod
from typing import Protocol

from infosec.infrastructure.interfaces.crypto.key_deriver import Passphrase


class IPassphraseReader(Protocol):
    @abstractmethod
    def read(self) -> Passphrase: ...
