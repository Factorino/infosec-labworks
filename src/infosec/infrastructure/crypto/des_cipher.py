import secrets
from typing import ClassVar, override

from Crypto.Cipher import DES

from infosec.infrastructure.errors.crypto import CryptoError
from infosec.infrastructure.interfaces.crypto.cipher import CipherKey, ICipher, Iv


class DesOfbCipher(ICipher):
    _KEY_SIZE: ClassVar[int] = 8
    _IV_SIZE: ClassVar[int] = 8

    @property
    @override
    def key_size(self) -> int:
        return self._KEY_SIZE

    @property
    @override
    def iv_size(self) -> int:
        return self._IV_SIZE

    @override
    def generate_iv(self) -> Iv:
        return Iv(secrets.token_bytes(self._IV_SIZE))

    @override
    def encrypt(self, plaintext: bytes, key: CipherKey, iv: Iv) -> bytes:
        return self._transform(plaintext, key, iv, decrypting=False)

    @override
    def decrypt(self, ciphertext: bytes, key: CipherKey, iv: Iv) -> bytes:
        return self._transform(ciphertext, key, iv, decrypting=True)

    def _transform(self, payload: bytes, key: CipherKey, iv: Iv, decrypting: bool) -> bytes:
        self._validate_material(key, iv)

        try:
            cipher = DES.new(key, DES.MODE_OFB, iv=iv)  # noqa: S304 — DES is the assigned cipher
            # In OFB both directions are the same XOR, but naming it helps.
            return cipher.decrypt(payload) if decrypting else cipher.encrypt(payload)
        except ValueError as e:
            raise CryptoError(msg=f"DES/OFB rejected the supplied material: {e}", fmt=False) from e

    def _validate_material(self, key: CipherKey, iv: Iv) -> None:
        if len(key) != self._KEY_SIZE:
            raise CryptoError(
                msg=f"DES key must be {self._KEY_SIZE} bytes, got {len(key)}",
                fmt=False,
            )
        if len(iv) != self._IV_SIZE:
            raise CryptoError(
                msg=f"DES/OFB IV must be {self._IV_SIZE} bytes, got {len(iv)}",
                fmt=False,
            )
