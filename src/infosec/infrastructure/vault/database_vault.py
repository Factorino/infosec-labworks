import asyncio
from datetime import UTC, datetime
import os
from pathlib import Path
from typing import ClassVar, Final, override

from infosec.infrastructure.errors.vault import (
    StaleRuntimeError,
    VaultAlreadyExistsError,
    VaultAlreadyUnlockedError,
    VaultCorruptedError,
    VaultLockedError,
    VaultNotFoundError,
)
from infosec.infrastructure.interfaces.crypto.cipher import CipherKey, ICipher, Iv
from infosec.infrastructure.interfaces.crypto.key_deriver import IKeyDeriver, Passphrase
from infosec.infrastructure.interfaces.vault.database_vault import (
    IDatabaseVault,
    RuntimeInfo,
    VaultState,
    VaultStatus,
)
from infosec.infrastructure.interfaces.vault.shredder import IFileShredder
from infosec.infrastructure.interfaces.vault.store_verifier import IStoreVerifier
from infosec.infrastructure.vault.header import VaultHeader
from infosec.infrastructure.vault.state import RuntimeState, RuntimeStateStore
from infosec.main.config.vault import VaultConfig


_DIR_MODE: Final[int] = 0o700
_FILE_MODE: Final[int] = 0o600


def _is_owner_live(pid: int | None) -> bool:
    return pid is None or _is_alive(pid)


def _is_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        # Another user's process, but it is alive.
        return True
    return True


class SqliteDatabaseVault(IDatabaseVault):
    _TMP_SUFFIX: ClassVar[str] = ".tmp"

    def __init__(
        self,
        config: VaultConfig,
        cipher: ICipher,
        key_deriver: IKeyDeriver,
        shredder: IFileShredder,
        verifier: IStoreVerifier,
    ) -> None:
        self._config: VaultConfig = config
        self._cipher: ICipher = cipher
        self._key_deriver: IKeyDeriver = key_deriver
        self._shredder: IFileShredder = shredder
        self._verifier: IStoreVerifier = verifier
        self._state_store = RuntimeStateStore(config.state_file)
        self._key: CipherKey | None = None

    @override
    async def status(self) -> VaultStatus:
        return await asyncio.to_thread(self._status)

    @override
    async def verify(self, passphrase: Passphrase) -> None:
        await asyncio.to_thread(self._decrypt_vault, passphrase)

    @override
    async def initialize(self, passphrase: Passphrase) -> RuntimeInfo:
        return await asyncio.to_thread(self._initialize, passphrase)

    @override
    async def unlock(self, passphrase: Passphrase, take_ownership: bool = True) -> RuntimeInfo:
        return await asyncio.to_thread(self._unlock, passphrase, take_ownership)

    @override
    async def lock(self, passphrase: Passphrase | None = None) -> None:
        await asyncio.to_thread(self._lock, passphrase)

    @override
    async def rekey(self, current: Passphrase, new: Passphrase) -> None:
        await asyncio.to_thread(self._rekey, current, new)

    @override
    async def discard_runtime(self) -> None:
        await asyncio.to_thread(self._discard_runtime)

    def _status(self) -> VaultStatus:
        vault: Path = self._config.vault_file
        runtime_db: Path = self._config.runtime_db_file
        exists: bool = vault.is_file()

        size: int | None = vault.stat().st_size if exists else None
        modified: datetime | None = (
            datetime.fromtimestamp(vault.stat().st_mtime, tz=UTC) if exists else None
        )

        state: RuntimeState | None = self._state_store.read()
        if state is None or not runtime_db.is_file():
            # State without a working copy points at nothing, so drop it —
            # otherwise the next unlock trips over a phantom owner.
            if state is not None:
                self._state_store.clear()
            return VaultStatus(
                state=VaultState.LOCKED if exists else VaultState.ABSENT,
                vault_path=vault,
                vault_size=size,
                vault_modified_at=modified,
            )

        return VaultStatus(
            state=VaultState.UNLOCKED if _is_owner_live(state.pid) else VaultState.STALE,
            vault_path=vault,
            vault_size=size,
            vault_modified_at=modified,
            runtime=RuntimeInfo(
                database_path=Path(state.plaintext_path),
                pid=state.pid,
                unlocked_at=state.unlocked_at,
            ),
        )

    def _initialize(self, passphrase: Passphrase) -> RuntimeInfo:
        status: VaultStatus = self._status()
        if status.state is not VaultState.ABSENT:
            raise VaultAlreadyExistsError(path=str(self._config.vault_file))

        self._prepare_runtime_dir()

        # An empty file is already a valid SQLite database. The schema and
        # ADMIN are added by the caller before the first lock.
        runtime_db: Path = self._config.runtime_db_file
        runtime_db.touch()
        runtime_db.chmod(_FILE_MODE)

        self._key = self._key_deriver.derive(passphrase)
        return self._claim_runtime(iv=self._cipher.generate_iv(), take_ownership=True)

    def _unlock(self, passphrase: Passphrase, take_ownership: bool) -> RuntimeInfo:
        status: VaultStatus = self._status()

        if status.state is VaultState.ABSENT:
            raise VaultNotFoundError(path=str(self._config.vault_file))

        if status.runtime is not None:
            if status.state is VaultState.STALE and status.runtime.pid is not None:
                raise StaleRuntimeError(
                    pid=status.runtime.pid,
                    path=str(status.runtime.database_path),
                )
            if status.runtime.pid != os.getpid():
                raise VaultAlreadyUnlockedError(pid=status.runtime.pid or 0)
            return status.runtime

        payload, key, iv = self._decrypt_vault(passphrase)

        self._prepare_runtime_dir()
        runtime_db: Path = self._config.runtime_db_file
        runtime_db.write_bytes(payload)
        runtime_db.chmod(_FILE_MODE)

        self._key = key
        return self._claim_runtime(iv=iv, take_ownership=take_ownership)

    def _lock(self, passphrase: Passphrase | None) -> None:
        status: VaultStatus = self._status()
        runtime: RuntimeInfo | None = status.runtime

        if runtime is None:
            raise VaultLockedError(reason="there is no decrypted working copy to re-encrypt")

        # Not our copy to seal if someone else is still using it.
        if runtime.pid is not None and runtime.pid != os.getpid() and _is_alive(runtime.pid):
            raise VaultAlreadyUnlockedError(pid=runtime.pid)

        self._seal(runtime.database_path, self._locking_key(passphrase, status))
        self._release_runtime()

    def _rekey(self, current: Passphrase, new: Passphrase) -> None:
        status: VaultStatus = self._status()

        if status.state is VaultState.ABSENT:
            raise VaultNotFoundError(path=str(self._config.vault_file))
        if status.state is not VaultState.LOCKED:
            raise VaultLockedError(reason="lock the working copy before changing the passphrase")

        payload, _, _ = self._decrypt_vault(current)
        self._write_vault(payload, self._key_deriver.derive(new))

    def _discard_runtime(self) -> None:
        self._require_recoverable()
        self._release_runtime()

    def _require_recoverable(self) -> RuntimeInfo:
        status: VaultStatus = self._status()
        runtime: RuntimeInfo | None = status.runtime

        if runtime is None:
            raise VaultLockedError(reason="there is no working copy to recover")
        if runtime.pid is not None and _is_alive(runtime.pid):
            raise VaultAlreadyUnlockedError(pid=runtime.pid)

        return runtime

    def _locking_key(self, passphrase: Passphrase | None, status: VaultStatus) -> CipherKey:
        if passphrase is None:
            if self._key is None:
                raise VaultLockedError(
                    reason="this process holds no key; supply the passphrase to lock"
                )
            return self._key

        if status.state is VaultState.ABSENT:
            return self._key_deriver.derive(passphrase)

        _, key, _ = self._decrypt_vault(passphrase)
        return key

    def _decrypt_vault(self, passphrase: Passphrase) -> tuple[bytes, CipherKey, Iv]:
        vault: Path = self._config.vault_file
        if not vault.is_file():
            raise VaultNotFoundError(path=str(vault))

        blob: bytes = vault.read_bytes()
        header, ciphertext = VaultHeader.unpack(blob, self._cipher.iv_size, str(vault))

        key: CipherKey = self._key_deriver.derive(passphrase)
        payload: bytes = self._cipher.decrypt(ciphertext, key, header.iv)

        # Throws on a wrong passphrase before any plaintext reaches the disk.
        self._verifier.verify(payload)

        return payload, key, header.iv

    def _seal(self, source: Path, key: CipherKey) -> None:
        if not source.is_file():
            raise VaultCorruptedError(
                path=str(source),
                reason="the decrypted working copy has disappeared",
            )
        self._write_vault(source.read_bytes(), key)

    def _write_vault(self, payload: bytes, key: CipherKey) -> None:
        vault: Path = self._config.vault_file
        tmp: Path = vault.with_name(vault.name + self._TMP_SUFFIX)

        iv: Iv = self._cipher.generate_iv()
        blob: bytes = VaultHeader(iv=iv).pack() + self._cipher.encrypt(payload, key, iv)

        vault.parent.mkdir(parents=True, exist_ok=True)
        with tmp.open("wb") as handle:
            handle.write(blob)
            handle.flush()
            os.fsync(handle.fileno())
        tmp.chmod(_FILE_MODE)

        # p.12 wants the old contents wiped, not just replaced.
        self._shredder.overwrite(vault)
        tmp.replace(vault)

    def _prepare_runtime_dir(self) -> None:
        runtime_root: Path = self._config.runtime_root
        runtime_root.mkdir(mode=_DIR_MODE, parents=True, exist_ok=True)
        runtime_root.chmod(_DIR_MODE)

    def _claim_runtime(self, iv: Iv, take_ownership: bool) -> RuntimeInfo:
        now: datetime = RuntimeStateStore.now()
        owner: int | None = os.getpid() if take_ownership else None
        self._state_store.write(
            RuntimeState(
                pid=owner,
                plaintext_path=str(self._config.runtime_db_file),
                unlocked_at=now,
                vault_iv=iv.hex(),
            )
        )
        return RuntimeInfo(
            database_path=self._config.runtime_db_file,
            pid=owner,
            unlocked_at=now,
        )

    def _release_runtime(self) -> None:
        self._shredder.shred(self._config.runtime_db_file)
        self._state_store.clear()
        self._key = None
