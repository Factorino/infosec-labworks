from typing import TYPE_CHECKING

from dishka import AsyncContainer

from infosec.application.commands.system.bootstrap_admin import BootstrapAdmin
from infosec.infrastructure.errors.vault import StaleRuntimeError, VaultLockedError
from infosec.infrastructure.interfaces.crypto.key_deriver import Passphrase
from infosec.infrastructure.interfaces.database.migrator import IMigrator
from infosec.infrastructure.interfaces.vault.database_vault import (
    IDatabaseVault,
    RuntimeInfo,
    VaultState,
    VaultStatus,
)


if TYPE_CHECKING:
    from infosec.application.commands.system.bootstrap_admin import BootstrapAdminResponse


async def prepare_store(container: AsyncContainer, passphrase: Passphrase) -> bool:
    vault: IDatabaseVault = await container.get(IDatabaseVault)
    status: VaultStatus = await vault.status()

    _reject_stale(status)

    if status.state is not VaultState.ABSENT:
        await vault.verify(passphrase)
        return False

    await _create_store(container, vault, passphrase)
    return True


async def open_store(container: AsyncContainer, passphrase: Passphrase) -> RuntimeInfo:
    vault: IDatabaseVault = await container.get(IDatabaseVault)
    migrator: IMigrator = await container.get(IMigrator)

    _reject_stale(await vault.status())

    runtime: RuntimeInfo = await vault.unlock(passphrase)
    try:
        await migrator.upgrade_head()
    except Exception:
        await close_store(vault)
        raise

    return runtime


async def close_store(vault: IDatabaseVault) -> None:
    try:
        await vault.lock()
    except VaultLockedError:
        return


async def _create_store(
    container: AsyncContainer,
    vault: IDatabaseVault,
    passphrase: Passphrase,
) -> None:
    # initialize() leaves the database unlocked and empty: without the schema
    # and ADMIN it would fail the p.14 check on the next open.
    await vault.initialize(passphrase)

    migrator: IMigrator = await container.get(IMigrator)
    await migrator.upgrade_head()
    await _seed_admin(container)

    await vault.lock()


async def _seed_admin(container: AsyncContainer) -> None:
    async with container() as request_container:
        command: BootstrapAdmin = await request_container.get(BootstrapAdmin)
        response: BootstrapAdminResponse = await command.execute()

    if not response.created:
        raise VaultLockedError(reason="the new store already held an ADMIN account")


def _reject_stale(status: VaultStatus) -> None:
    if status.state is not VaultState.STALE or status.runtime is None:
        return
    if status.runtime.pid is None:
        return

    raise StaleRuntimeError(
        pid=status.runtime.pid,
        path=str(status.runtime.database_path),
    )
