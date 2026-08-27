import os
from pathlib import Path
import secrets
from typing import override

from infosec.infrastructure.interfaces.vault.shredder import IFileShredder


class OverwriteFileShredder(IFileShredder):
    def __init__(self, passes: int) -> None:
        if passes < 1:
            raise ValueError(f"OverwriteFileShredder passes must be at least 1, got {passes}")
        self._passes: int = passes

    @override
    def overwrite(self, path: Path) -> None:
        if not path.is_file():
            return

        size: int = path.stat().st_size
        if size == 0:
            return

        with path.open("r+b") as handle:
            for _ in range(self._passes):
                handle.seek(0)
                handle.write(secrets.token_bytes(size))
                handle.flush()
                os.fsync(handle.fileno())

    @override
    def shred(self, path: Path) -> None:
        if not path.is_file():
            return

        self.overwrite(path)
        path.unlink()
