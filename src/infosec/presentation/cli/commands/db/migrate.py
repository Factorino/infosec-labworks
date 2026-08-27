from typing import override

from pydantic import BaseModel, ConfigDict

from infosec.infrastructure.interfaces.database.migrator import IMigrator
from infosec.presentation.cli.commands.base import CliCommand


class MigrateStoreResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    revision: str | None


class MigrateStore(CliCommand[None, MigrateStoreResponse]):
    def __init__(self, migrator: IMigrator) -> None:
        self._migrator: IMigrator = migrator

    @override
    async def execute(self, request: None = None) -> MigrateStoreResponse:
        await self._migrator.upgrade_head()
        return MigrateStoreResponse(revision=await self._migrator.current_revision())
