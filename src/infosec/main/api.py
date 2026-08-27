import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
import os
import sys
from typing import TYPE_CHECKING

from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
import uvicorn

from infosec.domain.errors.base import AppError
from infosec.infrastructure.interfaces.crypto.key_deriver import Passphrase
from infosec.infrastructure.interfaces.vault.database_vault import IDatabaseVault
from infosec.infrastructure.interfaces.vault.passphrase_reader import IPassphraseReader
from infosec.infrastructure.vault.passphrase_reader import EnvOrTtyPassphraseReader
from infosec.main.config.config import Config, load_config
from infosec.main.di.container import create_container
from infosec.main.exit_codes import exit_code_for
from infosec.main.store import close_store, open_store, prepare_store
from infosec.presentation.api.handlers.error import app_error_handler
from infosec.presentation.api.middlewares.session_activity import SessionActivityMiddleware
from infosec.presentation.api.routers.auth import router as auth_router
from infosec.presentation.api.routers.root import router as root_router
from infosec.presentation.api.routers.session import router as session_router
from infosec.presentation.api.routers.user import router as user_router


if TYPE_CHECKING:
    from dishka import AsyncContainer


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    container: AsyncContainer = app.state.dishka_container
    reader: IPassphraseReader = await container.get(IPassphraseReader)
    # Grab it now: a closed container hands out nothing, and this object holds
    # the key needed to re-encrypt.
    vault: IDatabaseVault = await container.get(IDatabaseVault)

    await open_store(container, reader.read())
    try:
        yield
    finally:
        # The engine keeps the decrypted file open, so close it first.
        await container.close()
        await close_store(vault)


def create_app(config: Config) -> FastAPI:
    app = FastAPI(
        title="Infosec API",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    container: AsyncContainer = create_container(config)
    setup_dishka(container, app)

    _include_middlewares(app, config)
    _include_routers(app)
    _include_handlers(app)

    return app


def _include_middlewares(app: FastAPI, config: Config) -> None:
    app.add_middleware(SessionActivityMiddleware)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.api.cors.allow_origins,
        allow_credentials=config.api.cors.allow_credentials,
        allow_methods=config.api.cors.allow_methods,
        allow_headers=config.api.cors.allow_headers,
        max_age=config.api.cors.max_age,
    )


def _include_routers(app: FastAPI) -> None:
    app.include_router(auth_router)
    app.include_router(root_router)
    app.include_router(session_router)
    app.include_router(user_router)


def _include_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, app_error_handler)
    app.add_exception_handler(Exception, app_error_handler)


async def _prepare(config: Config, passphrase: Passphrase) -> None:
    container: AsyncContainer = create_container(config)
    try:
        await prepare_store(container, passphrase)
    finally:
        await container.close()


def _acquire_passphrase(config: Config) -> Passphrase:
    passphrase: Passphrase = EnvOrTtyPassphraseReader(config.vault.passphrase_env).read()
    os.environ[config.vault.passphrase_env] = passphrase
    return passphrase


def main() -> None:
    config: Config = load_config()

    # p.15: a wrong or withheld passphrase should end things with a readable
    # line, not with a uvicorn traceback.
    try:
        passphrase: Passphrase = _acquire_passphrase(config)
        asyncio.run(_prepare(config, passphrase))
    except AppError as error:
        print(f"error: {error}", file=sys.stderr)  # noqa: T201 — pre-logging entry point
        raise SystemExit(exit_code_for(error)) from error

    app: FastAPI = create_app(config)

    uvicorn.run(
        app,
        host=config.api.host,
        port=config.api.port,
        reload=config.api.debug,
        workers=config.api.workers,
    )


if __name__ == "__main__":
    main()
