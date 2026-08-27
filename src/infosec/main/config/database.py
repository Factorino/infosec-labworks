from pathlib import Path
from typing import Self

from pydantic import Field, model_validator

from infosec.main.config.base import BaseConfig


_SQLITE_SCHEME: str = "sqlite"


class DatabaseConfig(BaseConfig):
    driver: str = Field(default="sqlite+aiosqlite", validation_alias="INFOSEC_DB_DRIVER")
    alembic_ini_path: str = "alembic.ini"

    @property
    def sync_driver(self) -> str:
        return self.driver.partition("+")[0]

    @property
    def alembic_ini_file(self) -> Path:
        return Path(self.alembic_ini_path)

    def dsn_for(self, path: Path) -> str:
        return f"{self.driver}:///{path}"

    def sync_dsn_for(self, path: Path) -> str:
        return f"{self.sync_driver}:///{path}"

    @model_validator(mode="after")
    def _validate_driver(self) -> Self:
        if self.sync_driver != _SQLITE_SCHEME:
            raise ValueError(
                f"Unsupported DatabaseConfig.driver: {self.driver!r}; "
                f"expected {_SQLITE_SCHEME!r} (optionally with '+dbapi')"
            )
        return self
