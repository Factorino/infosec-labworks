import asyncio
from collections.abc import Callable
from dataclasses import dataclass
from typing import cast

from dishka import AsyncContainer
import typer

from infosec.domain.errors.base import AppError
from infosec.infrastructure.interfaces.crypto.key_deriver import Passphrase
from infosec.infrastructure.interfaces.vault.database_vault import IDatabaseVault
from infosec.infrastructure.interfaces.vault.passphrase_reader import IPassphraseReader
from infosec.main.config.config import Config
from infosec.main.exit_codes import ExitCode
from infosec.main.store import close_store, open_store
from infosec.presentation.cli.commands.base import CliCommand
from infosec.presentation.cli.handlers.error import CliErrorHandler
from infosec.presentation.cli.io.output import ConsoleWriter
from infosec.presentation.cli.io.prompts import Prompter


type Renderer[ResponseData] = Callable[[ConsoleWriter, ResponseData], None]
type RequestBuilder[RequestData] = Callable[["Ask"], RequestData]


@dataclass(slots=True)
class Ask:
    prompter: Prompter
    reader: IPassphraseReader

    def passphrase(self) -> Passphrase:
        return self.reader.read()

    def current_passphrase(self) -> Passphrase:
        return self.reader.read()

    def new_passphrase(self) -> Passphrase:
        return self.prompter.new_passphrase()

    def password(self) -> str:
        return self.prompter.password()

    def new_password(self) -> str:
        return self.prompter.new_password()


@dataclass(slots=True)
class CliState:
    config: Config
    container: AsyncContainer


def cli_state(ctx: typer.Context) -> CliState:
    return cast("CliState", ctx.obj)


def run[RequestData, ResponseData](
    ctx: typer.Context,
    command: type[CliCommand[RequestData, ResponseData]],
    request: RequestData,
    render: Renderer[ResponseData] | None = None,
    with_store: bool = False,
) -> None:
    run_interactive(ctx, command, lambda _: request, render, with_store=with_store)


def run_interactive[RequestData, ResponseData](
    ctx: typer.Context,
    command: type[CliCommand[RequestData, ResponseData]],
    build: RequestBuilder[RequestData],
    render: Renderer[ResponseData] | None = None,
    with_store: bool = False,
) -> None:
    raise typer.Exit(asyncio.run(_run(cli_state(ctx), command, build, render, with_store)))


async def _run[RequestData, ResponseData](
    state: CliState,
    command: type[CliCommand[RequestData, ResponseData]],
    build: RequestBuilder[RequestData],
    render: Renderer[ResponseData] | None,
    with_store: bool,
) -> int:
    container: AsyncContainer = state.container
    writer: ConsoleWriter = await container.get(ConsoleWriter)
    handler: CliErrorHandler = await container.get(CliErrorHandler)
    prompter: Prompter = await container.get(Prompter)
    reader: IPassphraseReader = await container.get(IPassphraseReader)
    ask = Ask(prompter=prompter, reader=reader)

    # Grab it now: a closed container hands out nothing, and this object holds
    # the key needed to re-encrypt.
    vault: IDatabaseVault | None = await container.get(IDatabaseVault) if with_store else None

    try:
        request: RequestData = build(ask)

        if with_store:
            await open_store(container, reader.read())

        async with container() as request_container:
            resolved: CliCommand[RequestData, ResponseData] = await request_container.get(command)
            response: ResponseData = await resolved.execute(request)
    except AppError as error:
        return handler.handle(error)
    except KeyboardInterrupt:
        return handler.interrupted()
    except Exception as error:  # noqa: BLE001 — the CLI reports, it does not crash
        return handler.unexpected(error)
    finally:
        # The engine keeps the decrypted file open, so close it first.
        await container.close()
        if vault is not None:
            await close_store(vault)

    if render is not None:
        render(writer, response)

    return ExitCode.OK
