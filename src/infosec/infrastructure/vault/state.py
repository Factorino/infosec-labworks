from datetime import UTC, datetime
import json
from pathlib import Path

from pydantic import BaseModel, ConfigDict, ValidationError


class RuntimeState(BaseModel):
    model_config = ConfigDict(frozen=True)

    pid: int | None
    plaintext_path: str
    unlocked_at: datetime
    vault_iv: str


class RuntimeStateStore:
    _ENCODING: str = "utf-8"
    _FILE_MODE: int = 0o600

    def __init__(self, path: Path) -> None:
        self._path: Path = path

    def read(self) -> RuntimeState | None:
        if not self._path.is_file():
            return None

        try:
            raw: str = self._path.read_text(encoding=self._ENCODING)
            return RuntimeState.model_validate_json(raw)
        except (OSError, ValidationError, json.JSONDecodeError):
            return None

    def write(self, state: RuntimeState) -> None:
        self._path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        self._path.write_text(state.model_dump_json(indent=2), encoding=self._ENCODING)
        self._path.chmod(self._FILE_MODE)

    def clear(self) -> None:
        self._path.unlink(missing_ok=True)

    @staticmethod
    def now() -> datetime:
        return datetime.now(tz=UTC)
