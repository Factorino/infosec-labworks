import hashlib
import hmac
from typing import override

from infosec.application.interfaces.auth.password_hasher import IPasswordHasher
from infosec.domain.value_objects.password import Password, PasswordHash


class Md5PasswordHasher(IPasswordHasher):
    @override
    def hash(self, password: Password) -> PasswordHash:
        digest: bytes = hashlib.md5(password.encode("utf-8"), usedforsecurity=False).digest()
        return PasswordHash(digest)

    @override
    def verify(self, plain: Password, hashed: PasswordHash) -> bool:
        candidate: bytes = hashlib.md5(plain.encode("utf-8"), usedforsecurity=False).digest()
        return hmac.compare_digest(candidate, hashed)
