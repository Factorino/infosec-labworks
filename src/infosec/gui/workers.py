from collections.abc import Mapping, Sequence
from pathlib import Path
import time
from typing import ClassVar, override

from PySide6.QtCore import QThread, Signal

from infosec.hashing.digest import HashingCancelledError, hash_file


class HashWorker(QThread):
    progressed: ClassVar[Signal] = Signal(int)
    completed: ClassVar[Signal] = Signal(object, float)
    failed: ClassVar[Signal] = Signal(str)
    cancelled: ClassVar[Signal] = Signal()

    def __init__(self, path: Path, digest_sizes: Sequence[int]) -> None:
        super().__init__()
        self._path: Path = path
        self._digest_sizes: tuple[int, ...] = tuple(digest_sizes)
        self._cancelled: bool = False

    def cancel(self) -> None:
        self._cancelled = True

    @override
    def run(self) -> None:
        started: float = time.perf_counter()
        try:
            digests: Mapping[int, bytes] = hash_file(
                self._path,
                self._digest_sizes,
                on_progress=self.progressed.emit,
                is_cancelled=lambda: self._cancelled,
            )
        except HashingCancelledError:
            self.cancelled.emit()
        except OSError as error:
            self.failed.emit(f"не удалось прочитать файл: {error.strerror or error}")
        else:
            self.completed.emit(dict(digests), time.perf_counter() - started)
