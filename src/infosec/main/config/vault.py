from pathlib import Path
from typing import ClassVar, Self

from pydantic import Field, model_validator

from infosec.main.config.base import BaseConfig


class VaultConfig(BaseConfig):
    _MIN_SHRED_PASSES: ClassVar[int] = 1
    _MAX_SHRED_PASSES: ClassVar[int] = 8

    vault_path: str = Field(
        default="data/app_db.sqlite.enc",
        validation_alias="INFOSEC_VAULT_PATH",
    )
    runtime_dir: str = Field(
        default="data/.runtime",
        validation_alias="INFOSEC_RUNTIME_DIR",
    )
    runtime_db_name: str = "app_db.sqlite"
    state_file_name: str = "vault.state.json"
    shred_passes: int = 1
    passphrase_env: str = "INFOSEC_DB_PASSPHRASE"  # noqa: S105 — a variable name, not a secret

    @property
    def vault_file(self) -> Path:
        return Path(self.vault_path)

    @property
    def runtime_root(self) -> Path:
        return Path(self.runtime_dir)

    @property
    def runtime_db_file(self) -> Path:
        return self.runtime_root / self.runtime_db_name

    @property
    def state_file(self) -> Path:
        return self.runtime_root / self.state_file_name

    @model_validator(mode="after")
    def _validate_paths(self) -> Self:
        for name in ("runtime_db_name", "state_file_name"):
            value: str = getattr(self, name)
            if Path(value).name != value or not value:
                raise ValueError(f"VaultConfig.{name} must be a bare file name, got {value!r}")

        # Locking wipes runtime_dir, so a vault kept inside it would be
        # destroyed by the very thing meant to save it.
        vault: Path = self.vault_file.resolve()
        runtime: Path = self.runtime_root.resolve()
        if vault == runtime or runtime in vault.parents:
            raise ValueError(
                f"VaultConfig.vault_path ({self.vault_path!r}) must not live inside "
                f"runtime_dir ({self.runtime_dir!r}): locking shreds the runtime directory"
            )

        return self

    @model_validator(mode="after")
    def _validate_shred_passes(self) -> Self:
        if not self._MIN_SHRED_PASSES <= self.shred_passes <= self._MAX_SHRED_PASSES:
            raise ValueError(
                f"VaultConfig.shred_passes must be between {self._MIN_SHRED_PASSES} "
                f"and {self._MAX_SHRED_PASSES}, got {self.shred_passes}"
            )
        return self
