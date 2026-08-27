import sqlite3
from typing import ClassVar, Final, override

from infosec.infrastructure.errors.crypto import InvalidPassphraseError
from infosec.infrastructure.interfaces.vault.store_verifier import IStoreVerifier


_SQLITE_MAGIC: Final[bytes] = b"SQLite format 3\x00"


class SqliteAdminVerifier(IStoreVerifier):
    _ADMIN_USERNAME: ClassVar[str] = "ADMIN"
    _TABLE: ClassVar[str] = "users"

    @override
    def verify(self, payload: bytes) -> None:
        if not payload.startswith(_SQLITE_MAGIC):
            raise InvalidPassphraseError(
                reason="the decrypted data is not a readable account store"
            )

        connection: sqlite3.Connection = sqlite3.connect(":memory:")
        try:
            connection.deserialize(payload)
            found: bool = self._has_admin(connection)
        except sqlite3.Error as e:
            raise InvalidPassphraseError(
                reason="the decrypted data is not a readable account store"
            ) from e
        finally:
            connection.close()

        if not found:
            raise InvalidPassphraseError(
                reason=f"the decrypted store holds no '{self._ADMIN_USERNAME}' account"
            )

    def _has_admin(self, connection: sqlite3.Connection) -> bool:
        # Table name is a constant, not user input.
        query: str = f"SELECT 1 FROM {self._TABLE} WHERE username = ? LIMIT 1"  # noqa: S608
        row: tuple[int] | None = connection.execute(query, (self._ADMIN_USERNAME,)).fetchone()
        return row is not None
