import asyncio
from pathlib import Path
from typing import override

from alembic import command
from alembic.config import Config as AlembicConfig
from alembic.runtime.migration import MigrationContext
from sqlalchemy import create_engine
from sqlalchemy.engine import Connection, Engine

from infosec.infrastructure.errors.base import InfrastructureError
from infosec.infrastructure.interfaces.database.migrator import IMigrator


class AlembicMigrator(IMigrator):
    def __init__(self, ini_path: Path, sync_dsn: str) -> None:
        self._ini_path: Path = ini_path
        self._sync_dsn: str = sync_dsn

    @override
    async def upgrade_head(self) -> None:
        await asyncio.to_thread(self._upgrade_head)

    @override
    async def current_revision(self) -> str | None:
        return await asyncio.to_thread(self._current_revision)

    def _upgrade_head(self) -> None:
        if not self._ini_path.is_file():
            raise InfrastructureError(
                msg=f"alembic config not found at '{self._ini_path}'",
                fmt=False,
            )
        command.upgrade(self._config(), "head")

    def _current_revision(self) -> str | None:
        engine: Engine = create_engine(self._sync_dsn)
        try:
            with engine.connect() as connection:
                return self._revision_of(connection)
        finally:
            engine.dispose()

    def _revision_of(self, connection: Connection) -> str | None:
        context: MigrationContext = MigrationContext.configure(connection)
        return context.get_current_revision()

    def _config(self) -> AlembicConfig:
        config = AlembicConfig(str(self._ini_path))
        # migrations/env.py resolves the URL from the app config itself; this is
        # set so the config is self-describing if that ever changes.
        config.set_main_option("sqlalchemy.url", self._sync_dsn)
        return config
