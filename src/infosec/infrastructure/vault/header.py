from dataclasses import dataclass
from typing import ClassVar, Self

from infosec.infrastructure.errors.vault import VaultCorruptedError
from infosec.infrastructure.interfaces.crypto.cipher import Iv


@dataclass(frozen=True, slots=True)
class VaultHeader:
    MAGIC: ClassVar[bytes] = b"INFOSEC1"

    iv: Iv

    @classmethod
    def size_for(cls, iv_size: int) -> int:
        return len(cls.MAGIC) + iv_size

    def pack(self) -> bytes:
        return self.MAGIC + self.iv

    @classmethod
    def unpack(cls, blob: bytes, iv_size: int, source: str) -> tuple[Self, bytes]:
        header_size: int = cls.size_for(iv_size)

        if len(blob) < header_size:
            raise VaultCorruptedError(
                path=source,
                reason=f"it is shorter than the {header_size}-byte header",
            )

        if not blob.startswith(cls.MAGIC):
            raise VaultCorruptedError(
                path=source,
                reason="it does not start with the vault signature",
            )

        return cls(iv=Iv(blob[len(cls.MAGIC) : header_size])), blob[header_size:]
