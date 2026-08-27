from dishka import AsyncContainer, BaseScope, Provider, Scope, provide

from infosec.application.commands.auth.change_password import ChangePassword
from infosec.application.interfaces.auth.identity_provider import IIdentityProvider
from infosec.application.interfaces.repositories.user import IUserRepository
from infosec.application.queries.user.search import SearchUsers
from infosec.infrastructure.auth.system_identity_provider import SystemIdentityProvider
from infosec.infrastructure.interfaces.database.migrator import IMigrator
from infosec.infrastructure.interfaces.process.supervisor import IProcessSupervisor
from infosec.infrastructure.interfaces.vault.database_vault import IDatabaseVault
from infosec.infrastructure.interfaces.vault.passphrase_reader import IPassphraseReader
from infosec.infrastructure.process.supervisor import SubprocessSupervisor
from infosec.main.config.about import ABOUT, AboutInfo
from infosec.main.config.api import APIConfig
from infosec.main.config.cli import CliConfig
from infosec.main.config.config import Config
from infosec.main.config.vault import VaultConfig
from infosec.presentation.cli.commands.admin.change_password import ChangeAdminPassword
from infosec.presentation.cli.commands.api.logs import ReadLogs
from infosec.presentation.cli.commands.api.restart import RestartApi
from infosec.presentation.cli.commands.api.start import StartApi
from infosec.presentation.cli.commands.api.status import ShowApiStatus
from infosec.presentation.cli.commands.api.stop import StopApi
from infosec.presentation.cli.commands.db.lock import LockVault
from infosec.presentation.cli.commands.db.migrate import MigrateStore
from infosec.presentation.cli.commands.db.recover import RecoverVault
from infosec.presentation.cli.commands.db.status import ShowVaultStatus
from infosec.presentation.cli.commands.db.unlock import UnlockVault
from infosec.presentation.cli.commands.info.about import ShowAbout
from infosec.presentation.cli.commands.info.doctor import Doctor
from infosec.presentation.cli.commands.passphrase.change import ChangePassphrase
from infosec.presentation.cli.commands.passphrase.set import SetPassphrase
from infosec.presentation.cli.commands.user.list import ListUsers
from infosec.presentation.cli.console import ErrConsole, OutConsole
from infosec.presentation.cli.handlers.error import CliErrorHandler
from infosec.presentation.cli.io.output import ConsoleWriter
from infosec.presentation.cli.io.prompts import Prompter, PromptingPassphraseReader
from infosec.presentation.cli.options import CliOutputOptions
from infosec.presentation.cli.styles import THEME


class CliProvider(Provider):
    scope: BaseScope | None = Scope.APP

    @provide
    def out_console(self, options: CliOutputOptions) -> OutConsole:
        # Rich auto-highlighting of numbers and paths is noise here.
        return OutConsole(theme=THEME, highlight=False, no_color=options.no_color)

    @provide
    def err_console(self, options: CliOutputOptions) -> ErrConsole:
        return ErrConsole(
            theme=THEME,
            stderr=True,
            highlight=False,
            no_color=options.no_color,
        )

    @provide
    def writer(
        self,
        out_console: OutConsole,
        err_console: ErrConsole,
        options: CliOutputOptions,
    ) -> ConsoleWriter:
        return ConsoleWriter(out_console, err_console, options)

    @provide
    def prompter(self, err_console: ErrConsole) -> Prompter:
        return Prompter(err_console)

    @provide
    def error_handler(self, writer: ConsoleWriter) -> CliErrorHandler:
        return CliErrorHandler(writer)

    @provide
    def passphrase_reader(self, prompter: Prompter, config: VaultConfig) -> IPassphraseReader:
        # Replaces the API's env-or-tty reader: the CLI asks through Rich.
        return PromptingPassphraseReader(prompter, env_var=config.passphrase_env)

    @provide
    def about(self) -> AboutInfo:
        return ABOUT

    @provide
    def supervisor(self, vault: VaultConfig, cli: CliConfig) -> IProcessSupervisor:
        return SubprocessSupervisor(
            pid_file=vault.runtime_root / cli.pid_file_name,
            log_file=vault.runtime_root / cli.log_file_name,
        )

    @provide(scope=Scope.REQUEST)
    def identity_provider(self, user_repository: IUserRepository) -> IIdentityProvider:
        # No session here — the passphrase is the authorisation, and the CLI
        # acts as ADMIN.
        return SystemIdentityProvider(user_repository)

    @provide(scope=Scope.REQUEST)
    def show_about(self, about: AboutInfo) -> ShowAbout:
        return ShowAbout(about)

    @provide(scope=Scope.REQUEST)
    def doctor(
        self,
        config: Config,
        about: AboutInfo,
        vault: IDatabaseVault,
        supervisor: IProcessSupervisor,
    ) -> Doctor:
        return Doctor(config, about, vault, supervisor)

    @provide(scope=Scope.REQUEST)
    def set_passphrase(self, container: AsyncContainer, vault: IDatabaseVault) -> SetPassphrase:
        return SetPassphrase(container, vault)

    @provide(scope=Scope.REQUEST)
    def change_passphrase(self, vault: IDatabaseVault) -> ChangePassphrase:
        return ChangePassphrase(vault)

    @provide(scope=Scope.REQUEST)
    def show_vault_status(self, vault: IDatabaseVault) -> ShowVaultStatus:
        return ShowVaultStatus(vault)

    @provide(scope=Scope.REQUEST)
    def unlock_vault(self, vault: IDatabaseVault, migrator: IMigrator) -> UnlockVault:
        return UnlockVault(vault, migrator)

    @provide(scope=Scope.REQUEST)
    def lock_vault(self, vault: IDatabaseVault) -> LockVault:
        return LockVault(vault)

    @provide(scope=Scope.REQUEST)
    def recover_vault(self, vault: IDatabaseVault) -> RecoverVault:
        return RecoverVault(vault)

    @provide(scope=Scope.REQUEST)
    def migrate_store(self, migrator: IMigrator) -> MigrateStore:
        return MigrateStore(migrator)

    @provide(scope=Scope.REQUEST)
    def start_api(
        self,
        vault: IDatabaseVault,
        supervisor: IProcessSupervisor,
        api_config: APIConfig,
        vault_config: VaultConfig,
    ) -> StartApi:
        return StartApi(vault, supervisor, api_config, vault_config)

    @provide(scope=Scope.REQUEST)
    def restart_api(
        self,
        vault: IDatabaseVault,
        supervisor: IProcessSupervisor,
        api_config: APIConfig,
        vault_config: VaultConfig,
        cli_config: CliConfig,
    ) -> RestartApi:
        return RestartApi(vault, supervisor, api_config, vault_config, cli_config)

    @provide(scope=Scope.REQUEST)
    def stop_api(
        self,
        supervisor: IProcessSupervisor,
        vault: IDatabaseVault,
        config: CliConfig,
    ) -> StopApi:
        return StopApi(supervisor, vault, config)

    @provide(scope=Scope.REQUEST)
    def show_api_status(
        self,
        supervisor: IProcessSupervisor,
        vault: IDatabaseVault,
        api_config: APIConfig,
    ) -> ShowApiStatus:
        return ShowApiStatus(supervisor, vault, api_config)

    @provide(scope=Scope.REQUEST)
    def read_logs(self, supervisor: IProcessSupervisor, config: CliConfig) -> ReadLogs:
        return ReadLogs(supervisor, config)

    @provide(scope=Scope.REQUEST)
    def change_admin_password(
        self,
        change_password: ChangePassword,
        identity_provider: IIdentityProvider,
    ) -> ChangeAdminPassword:
        return ChangeAdminPassword(change_password, identity_provider)

    @provide(scope=Scope.REQUEST)
    def list_users(self, search_users: SearchUsers) -> ListUsers:
        return ListUsers(search_users)
