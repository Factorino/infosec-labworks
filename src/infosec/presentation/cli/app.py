from typing import Annotated

import typer

from infosec.infrastructure.interfaces.vault.database_vault import VaultState
from infosec.presentation.cli import constants, renderers
from infosec.presentation.cli.commands.admin.change_password import (
    ChangeAdminPassword,
    ChangeAdminPasswordRequest,
    ChangeAdminPasswordResponse,
)
from infosec.presentation.cli.commands.api.logs import ReadLogs, ReadLogsRequest, ReadLogsResponse
from infosec.presentation.cli.commands.api.restart import (
    RestartApi,
    RestartApiRequest,
    RestartApiResponse,
)
from infosec.presentation.cli.commands.api.start import (
    StartApi,
    StartApiRequest,
    StartApiResponse,
)
from infosec.presentation.cli.commands.api.status import ApiStatusResponse, ShowApiStatus
from infosec.presentation.cli.commands.api.stop import StopApi, StopApiResponse
from infosec.presentation.cli.commands.db.lock import (
    LockVault,
    LockVaultRequest,
    LockVaultResponse,
)
from infosec.presentation.cli.commands.db.migrate import MigrateStore, MigrateStoreResponse
from infosec.presentation.cli.commands.db.recover import (
    RecoverVault,
    RecoverVaultRequest,
    RecoverVaultResponse,
)
from infosec.presentation.cli.commands.db.status import ShowVaultStatus, ShowVaultStatusResponse
from infosec.presentation.cli.commands.db.unlock import (
    UnlockVault,
    UnlockVaultRequest,
    UnlockVaultResponse,
)
from infosec.presentation.cli.commands.info.about import ShowAbout, ShowAboutResponse
from infosec.presentation.cli.commands.info.doctor import Doctor, DoctorResponse
from infosec.presentation.cli.commands.passphrase.change import (
    ChangePassphrase,
    ChangePassphraseRequest,
    ChangePassphraseResponse,
)
from infosec.presentation.cli.commands.passphrase.set import (
    SetPassphrase,
    SetPassphraseRequest,
    SetPassphraseResponse,
)
from infosec.presentation.cli.commands.user.list import (
    ListUsers,
    ListUsersRequest,
    ListUsersResponse,
)
from infosec.presentation.cli.io.output import ConsoleWriter
from infosec.presentation.cli.options import CliOutputOptions
from infosec.presentation.cli.runner import Ask, CliState, run, run_interactive


app = typer.Typer(
    name=constants.APP_NAME,
    help=constants.APP_HELP,
    no_args_is_help=True,
    add_completion=False,
    pretty_exceptions_enable=False,
)

api_app = typer.Typer(help=constants.GROUP_API_HELP, no_args_is_help=True)
db_app = typer.Typer(help=constants.GROUP_DB_HELP, no_args_is_help=True)
passphrase_app = typer.Typer(help=constants.GROUP_PASSPHRASE_HELP, no_args_is_help=True)
admin_app = typer.Typer(help=constants.GROUP_ADMIN_HELP, no_args_is_help=True)
user_app = typer.Typer(help=constants.GROUP_USER_HELP, no_args_is_help=True)
info_app = typer.Typer(help=constants.GROUP_INFO_HELP, no_args_is_help=True)

app.add_typer(api_app, name=constants.GROUP_API)
app.add_typer(db_app, name=constants.GROUP_DB)
app.add_typer(passphrase_app, name=constants.GROUP_PASSPHRASE)
app.add_typer(admin_app, name=constants.GROUP_ADMIN)
app.add_typer(user_app, name=constants.GROUP_USER)
app.add_typer(info_app, name=constants.GROUP_INFO)


@app.callback()
def main(
    ctx: typer.Context,
    quiet: Annotated[bool, typer.Option("--quiet", "-q", help=constants.OPT_QUIET_HELP)] = False,
    no_color: Annotated[
        bool, typer.Option("--no-color", help=constants.OPT_NO_COLOR_HELP)
    ] = False,
) -> None:
    # Imported here so `--help` does not pay for the whole composition root.
    from infosec.main.config.config import load_config  # noqa: PLC0415
    from infosec.main.di.container import create_cli_container  # noqa: PLC0415

    config = load_config()
    options = CliOutputOptions(quiet=quiet, no_color=no_color)
    ctx.obj = CliState(config=config, container=create_cli_container(config, options))


def _render_set_passphrase(writer: ConsoleWriter, response: SetPassphraseResponse) -> None:
    writer.success(constants.MSG_STORE_CREATED)
    writer.hint(constants.HINT_STORE_CREATED.format(path=response.vault_path))


@passphrase_app.command("set", help=constants.CMD_PASSPHRASE_SET_HELP)
def passphrase_set(ctx: typer.Context) -> None:
    run_interactive(
        ctx,
        SetPassphrase,
        lambda ask: SetPassphraseRequest(passphrase=ask.new_passphrase()),
        _render_set_passphrase,
    )


def _render_change_passphrase(writer: ConsoleWriter, response: ChangePassphraseResponse) -> None:
    writer.success(constants.MSG_PASSPHRASE_CHANGED.format(path=response.vault_path))


@passphrase_app.command("change", help=constants.CMD_PASSPHRASE_CHANGE_HELP)
def passphrase_change(ctx: typer.Context) -> None:
    run_interactive(
        ctx,
        ChangePassphrase,
        lambda ask: ChangePassphraseRequest(
            current=ask.current_passphrase(),
            new=ask.new_passphrase(),
        ),
        _render_change_passphrase,
    )


def _render_vault_status(writer: ConsoleWriter, response: ShowVaultStatusResponse) -> None:
    writer.payload(renderers.vault_status_table(response.status))


@db_app.command("status", help=constants.CMD_DB_STATUS_HELP)
def db_status(ctx: typer.Context) -> None:
    run(ctx, ShowVaultStatus, None, _render_vault_status)


def _render_unlock(writer: ConsoleWriter, response: UnlockVaultResponse) -> None:
    writer.success(constants.MSG_VAULT_UNLOCKED.format(path=response.runtime.database_path))
    writer.hint(constants.HINT_VAULT_UNLOCKED)


@db_app.command("unlock", help=constants.CMD_DB_UNLOCK_HELP)
def db_unlock(
    ctx: typer.Context,
    migrate: Annotated[bool, typer.Option("--migrate", help=constants.OPT_MIGRATE_HELP)] = False,
) -> None:
    run_interactive(
        ctx,
        UnlockVault,
        lambda ask: UnlockVaultRequest(passphrase=ask.passphrase(), migrate=migrate),
        _render_unlock,
    )


def _render_lock(writer: ConsoleWriter, response: LockVaultResponse) -> None:
    writer.success(constants.MSG_VAULT_LOCKED.format(path=response.vault_path))


@db_app.command("lock", help=constants.CMD_DB_LOCK_HELP)
def db_lock(ctx: typer.Context) -> None:
    run_interactive(
        ctx,
        LockVault,
        lambda ask: LockVaultRequest(passphrase=ask.passphrase()),
        _render_lock,
    )


def _render_migrate(writer: ConsoleWriter, response: MigrateStoreResponse) -> None:
    writer.success(constants.MSG_MIGRATED.format(revision=response.revision))


@db_app.command("migrate", help=constants.CMD_DB_MIGRATE_HELP)
def db_migrate(ctx: typer.Context) -> None:
    run(ctx, MigrateStore, None, _render_migrate, with_store=True)


def _render_recover(writer: ConsoleWriter, response: RecoverVaultResponse) -> None:
    if response.discarded:
        writer.warning(constants.MSG_RECOVER_DISCARDED.format(path=response.orphan.database_path))
    else:
        writer.success(constants.MSG_RECOVER_KEPT)


@db_app.command("recover", help=constants.CMD_DB_RECOVER_HELP)
def db_recover(
    ctx: typer.Context,
    discard: Annotated[bool, typer.Option("--discard", help=constants.OPT_DISCARD_HELP)] = False,
) -> None:
    def build(ask: Ask) -> RecoverVaultRequest:
        if discard:
            return RecoverVaultRequest(discard=True)
        return RecoverVaultRequest(passphrase=ask.passphrase())

    run_interactive(ctx, RecoverVault, build, _render_recover)


def _render_start(writer: ConsoleWriter, response: StartApiResponse) -> None:
    writer.success(
        constants.MSG_API_STARTED.format(
            pid=response.process.pid,
            host=response.host,
            port=response.port,
        )
    )
    writer.hint(constants.HINT_API_LOGS.format(path=response.log_file))


@api_app.command("start", help=constants.CMD_API_START_HELP)
def api_start(ctx: typer.Context) -> None:
    run_interactive(
        ctx,
        StartApi,
        lambda ask: StartApiRequest(passphrase=ask.passphrase()),
        _render_start,
    )


def _render_stop(writer: ConsoleWriter, response: StopApiResponse) -> None:
    writer.success(constants.MSG_API_STOPPED.format(pid=response.pid))
    if response.vault_state is not VaultState.LOCKED:
        writer.warning(constants.MSG_VAULT_NOT_SEALED)
        writer.hint(constants.HINT_RECOVER)


@api_app.command("stop", help=constants.CMD_API_STOP_HELP)
def api_stop(ctx: typer.Context) -> None:
    run(ctx, StopApi, None, _render_stop)


def _render_restart(writer: ConsoleWriter, response: RestartApiResponse) -> None:
    if response.stopped_pid is None:
        writer.info(constants.MSG_API_WAS_DOWN)
    writer.success(constants.MSG_API_RESTARTED.format(pid=response.process.pid))
    writer.hint(f"http://{response.host}:{response.port}")


@api_app.command("restart", help=constants.CMD_API_RESTART_HELP)
def api_restart(ctx: typer.Context) -> None:
    run_interactive(
        ctx,
        RestartApi,
        lambda ask: RestartApiRequest(passphrase=ask.passphrase()),
        _render_restart,
    )


def _render_api_status(writer: ConsoleWriter, response: ApiStatusResponse) -> None:
    writer.payload(renderers.api_status_table(response))


@api_app.command("status", help=constants.CMD_API_STATUS_HELP)
def api_status(ctx: typer.Context) -> None:
    run(ctx, ShowApiStatus, None, _render_api_status)


def _render_logs(writer: ConsoleWriter, response: ReadLogsResponse) -> None:
    for line in response.lines:
        writer.line(line)


@api_app.command("logs", help=constants.CMD_API_LOGS_HELP)
def api_logs(
    ctx: typer.Context,
    lines: Annotated[
        int | None, typer.Option("--lines", "-n", help=constants.OPT_LINES_HELP)
    ] = None,
) -> None:
    run(ctx, ReadLogs, ReadLogsRequest(lines=lines), _render_logs)


def _render_admin_password(writer: ConsoleWriter, response: ChangeAdminPasswordResponse) -> None:
    writer.success(constants.MSG_PASSWORD_CHANGED.format(username=response.username))


@admin_app.command("change-password", help=constants.CMD_ADMIN_CHANGE_PASSWORD_HELP)
def admin_change_password(ctx: typer.Context) -> None:
    run_interactive(
        ctx,
        ChangeAdminPassword,
        lambda ask: ChangeAdminPasswordRequest(
            old_password=ask.password(),
            new_password=ask.new_password(),
        ),
        _render_admin_password,
        with_store=True,
    )


def _render_users(writer: ConsoleWriter, response: ListUsersResponse) -> None:
    writer.payload(renderers.users_table(response))
    writer.info(constants.MSG_USERS_TOTAL.format(total=response.total))


@user_app.command("list", help=constants.CMD_USER_LIST_HELP)
def user_list(
    ctx: typer.Context,
    page: Annotated[int, typer.Option("--page", help=constants.OPT_PAGE_HELP)] = 1,
    page_size: Annotated[int, typer.Option("--page-size", help=constants.OPT_PAGE_SIZE_HELP)] = 25,
) -> None:
    run(
        ctx,
        ListUsers,
        ListUsersRequest(page=page, page_size=page_size),
        _render_users,
        with_store=True,
    )


def _render_about(writer: ConsoleWriter, response: ShowAboutResponse) -> None:
    writer.payload(renderers.about_panel(response.about))


@info_app.command("about", help=constants.CMD_ABOUT_HELP)
def about(ctx: typer.Context) -> None:
    run(ctx, ShowAbout, None, _render_about)


def _render_doctor(writer: ConsoleWriter, response: DoctorResponse) -> None:
    writer.payload(renderers.doctor_panel(response))


@info_app.command("doctor", help=constants.CMD_DOCTOR_HELP)
def doctor(ctx: typer.Context) -> None:
    run(ctx, Doctor, None, _render_doctor)
