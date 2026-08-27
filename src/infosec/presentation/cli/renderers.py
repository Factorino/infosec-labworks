from rich import box
from rich.console import Group, RenderableType
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from infosec.infrastructure.interfaces.vault.database_vault import VaultStatus
from infosec.main.config.about import AboutInfo
from infosec.presentation.cli import constants, formatters
from infosec.presentation.cli.commands.api.status import ApiStatusResponse
from infosec.presentation.cli.commands.info.doctor import DoctorResponse
from infosec.presentation.cli.commands.user.list import ListUsersResponse


def _definitions(rows: list[tuple[str, RenderableType]]) -> Table:
    table = Table.grid(padding=(0, 2))
    table.add_column(style="label", justify="right", no_wrap=True)
    table.add_column(style="value")
    for label, value in rows:
        table.add_row(label, value)
    return table


def about_panel(info: AboutInfo) -> Panel:
    header = Text(info.full_name, style="heading")
    subtitle = Text(info.subtitle, style="hint")

    details: Table = _definitions(
        [
            (constants.LABEL_LAB, info.lab),
            (constants.LABEL_AUTHOR, info.author),
            (constants.LABEL_GROUP, info.group),
            (constants.LABEL_VARIANT, f"№{info.variant_number}"),
            (constants.LABEL_PASSWORD_RULE, info.password_rule),
            (constants.LABEL_CIPHER, info.cipher_note),
            (constants.LABEL_HASH, info.hash_note),
            (constants.LABEL_AUTH, info.auth_note),
        ]
    )

    body = Group(header, subtitle, Text(), details, Text(), Text(info.storage_note, style="hint"))
    return Panel(body, title=constants.TITLE_ABOUT, border_style="info", padding=(1, 2))


def vault_status_table(status: VaultStatus) -> Table:
    label, style = formatters.vault_state(status.state)

    rows: list[tuple[str, RenderableType]] = [
        (constants.LABEL_STATE, Text(label, style=style)),
        (constants.LABEL_VAULT_FILE, Text(formatters.path(status.vault_path), style="path")),
        (constants.LABEL_SIZE, formatters.size(status.vault_size)),
        (constants.LABEL_MODIFIED, formatters.moment(status.vault_modified_at)),
    ]

    if status.runtime is not None:
        owner: str = (
            constants.VALUE_UNOWNED if status.runtime.pid is None else str(status.runtime.pid)
        )
        rows += [
            (
                constants.LABEL_WORKING_COPY,
                Text(formatters.path(status.runtime.database_path), style="path"),
            ),
            (constants.LABEL_OWNER, owner),
            (constants.LABEL_UNLOCKED_AT, formatters.moment(status.runtime.unlocked_at)),
        ]

    return _definitions(rows)


def api_status_table(response: ApiStatusResponse) -> Table:
    vault_label, vault_style = formatters.vault_state(response.vault.state)

    if response.process is None:
        running: Text = Text(constants.VALUE_STOPPED, style="api.stopped")
        rows: list[tuple[str, RenderableType]] = [(constants.LABEL_SERVER, running)]
    else:
        rows = [
            (constants.LABEL_SERVER, Text(constants.VALUE_RUNNING, style="api.running")),
            (constants.LABEL_PID, str(response.process.pid)),
            (constants.LABEL_UPTIME, formatters.elapsed(response.process.started_at)),
        ]

    rows += [
        (constants.LABEL_ENDPOINT, f"http://{response.host}:{response.port}"),
        (constants.LABEL_STORE, Text(vault_label, style=vault_style)),
        (constants.LABEL_LOG_FILE, Text(response.log_file, style="path")),
    ]
    return _definitions(rows)


def users_table(response: ListUsersResponse) -> Table:
    table = Table(box=box.SIMPLE_HEAD, header_style="heading", expand=False)
    table.add_column(constants.COL_USERNAME, no_wrap=True)
    table.add_column(constants.COL_ROLE)
    table.add_column(constants.COL_STATUS)
    table.add_column(constants.COL_RESTRICTIONS, justify="center")
    table.add_column(constants.COL_MIN_LENGTH, justify="right")
    table.add_column(constants.COL_EXPIRES, justify="right")
    table.add_column(constants.COL_PASSWORD_CHANGED)

    for user in response.users:
        role_label, role_style = formatters.user_role(user.role)
        status_label, status_style = formatters.user_status(user.status)
        policy = user.password_policy

        table.add_row(
            user.username,
            Text(role_label, style=role_style),
            Text(status_label, style=status_style),
            constants.VALUE_YES if policy.restrictions_enabled else constants.VALUE_NO,
            str(policy.min_length) if policy.min_length else constants.VALUE_NONE,
            formatters.months(policy.expires_months),
            formatters.moment(user.password_changed_at),
        )

    return table


def doctor_panel(response: DoctorResponse) -> Panel:
    vault_label, vault_style = formatters.vault_state(response.vault.state)
    server: Text = (
        Text(constants.VALUE_STOPPED, style="api.stopped")
        if response.process is None
        else Text(f"{constants.VALUE_RUNNING} (pid {response.process.pid})", style="api.running")
    )

    rows: list[tuple[str, RenderableType]] = [
        (constants.LABEL_VARIANT, f"№{response.about.variant_number}"),
        (constants.LABEL_CIPHER, response.about.cipher_note),
        (constants.LABEL_HASH, response.about.hash_note),
        (constants.LABEL_STORE, Text(vault_label, style=vault_style)),
        (
            constants.LABEL_VAULT_FILE,
            Text(formatters.path(response.vault.vault_path), style="path"),
        ),
        (constants.LABEL_SIZE, formatters.size(response.vault.vault_size)),
        (constants.LABEL_RUNTIME_DIR, Text(response.runtime_dir, style="path")),
        (constants.LABEL_SERVER, server),
        (constants.LABEL_ENDPOINT, response.api_endpoint),
        (constants.LABEL_DRIVER, response.config_driver),
    ]

    return Panel(
        _definitions(rows),
        title=constants.TITLE_DOCTOR,
        border_style="info",
        padding=(1, 2),
    )
