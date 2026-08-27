import hashlib
from typing import ClassVar, override

from infosec.infrastructure.errors.crypto import KeyDerivationError
from infosec.infrastructure.interfaces.crypto.cipher import CipherKey
from infosec.infrastructure.interfaces.crypto.key_deriver import IKeyDeriver, Passphrase


class Md5KeyDeriver(IKeyDeriver):
    _DIGEST_SIZE: ClassVar[int] = 16

    def __init__(self, key_size: int) -> None:
        if not 0 < key_size <= self._DIGEST_SIZE:
            raise ValueError(
                f"Md5KeyDeriver key_size must be between 1 and {self._DIGEST_SIZE}, got {key_size}"
            )
        self._key_size: int = key_size

    @override
    def derive(self, passphrase: Passphrase) -> CipherKey:
        if not passphrase:
            raise KeyDerivationError(reason="the passphrase is empty")

        digest: bytes = hashlib.md5(
            passphrase.encode("utf-8"),
            usedforsecurity=False,
        ).digest()
        return CipherKey(digest[: self._key_size])
