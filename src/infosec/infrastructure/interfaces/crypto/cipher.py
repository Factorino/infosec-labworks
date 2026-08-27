from abc import abstractmethod
from typing import NewType, Protocol


CipherKey = NewType("CipherKey", bytes)
Iv = NewType("Iv", bytes)


class ICipher(Protocol):
    @property
    @abstractmethod
    def key_size(self) -> int: ...

    @property
    @abstractmethod
    def iv_size(self) -> int: ...

    @abstractmethod
    def generate_iv(self) -> Iv: ...

    @abstractmethod
    def encrypt(self, plaintext: bytes, key: CipherKey, iv: Iv) -> bytes: ...

    @abstractmethod
    def decrypt(self, ciphertext: bytes, key: CipherKey, iv: Iv) -> bytes: ...
