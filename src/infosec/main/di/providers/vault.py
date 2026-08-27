from dishka import BaseScope, Provider, Scope, provide

from infosec.infrastructure.database.common.migrator import AlembicMigrator
from infosec.infrastructure.interfaces.crypto.cipher import ICipher
from infosec.infrastructure.interfaces.crypto.key_deriver import IKeyDeriver
from infosec.infrastructure.interfaces.database.migrator import IMigrator
from infosec.infrastructure.interfaces.vault.database_vault import IDatabaseVault
from infosec.infrastructure.interfaces.vault.passphrase_reader import IPassphraseReader
from infosec.infrastructure.interfaces.vault.shredder import IFileShredder
from infosec.infrastructure.interfaces.vault.store_verifier import IStoreVerifier
from infosec.infrastructure.vault.database_vault import SqliteDatabaseVault
from infosec.infrastructure.vault.passphrase_reader import EnvOrTtyPassphraseReader
from infosec.infrastructure.vault.shredder import OverwriteFileShredder
from infosec.infrastructure.vault.store_verifier import SqliteAdminVerifier
from infosec.main.config.database import DatabaseConfig
from infosec.main.config.vault import VaultConfig


class VaultProvider(Provider):
    scope: BaseScope | None = Scope.APP

    @provide
    def shredder(self, config: VaultConfig) -> IFileShredder:
        return OverwriteFileShredder(passes=config.shred_passes)

    @provide
    def store_verifier(self) -> IStoreVerifier:
        return SqliteAdminVerifier()

    @provide
    def migrator(self, database: DatabaseConfig, vault: VaultConfig) -> IMigrator:
        return AlembicMigrator(
            ini_path=database.alembic_ini_file,
            sync_dsn=database.sync_dsn_for(vault.runtime_db_file),
        )

    @provide
    def database_vault(
        self,
        config: VaultConfig,
        cipher: ICipher,
        key_deriver: IKeyDeriver,
        shredder: IFileShredder,
        verifier: IStoreVerifier,
    ) -> IDatabaseVault:
        # APP scope on purpose: the key lives on the instance between unlock
        # and lock, so both have to hit the same object.
        return SqliteDatabaseVault(
            config=config,
            cipher=cipher,
            key_deriver=key_deriver,
            shredder=shredder,
            verifier=verifier,
        )


class ApiVaultProvider(Provider):
    scope: BaseScope | None = Scope.APP

    @provide
    def passphrase_reader(self, config: VaultConfig) -> IPassphraseReader:
        return EnvOrTtyPassphraseReader(env_var=config.passphrase_env)
