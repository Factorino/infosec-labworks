from pathlib import Path
import time
from typing import ClassVar, override

from PySide6.QtCore import QThread, Signal

from infosec.container import (
    CancelledError,
    ContainerError,
    Result,
    decrypt_file,
    encrypt_file,
)


class CryptWorker(QThread):
    progressed: ClassVar[Signal] = Signal(int)
    completed: ClassVar[Signal] = Signal(object, float)
    failed: ClassVar[Signal] = Signal(str)
    cancelled: ClassVar[Signal] = Signal()

    def __init__(
        self,
        source: Path,
        target: Path,
        password: bytes,
        *,
        decrypting: bool,
    ) -> None:
        super().__init__()
        self._source: Path = source
        self._target: Path = target
        self._password: bytes = password
        self._decrypting: bool = decrypting
        self._cancelled: bool = False

    def cancel(self) -> None:
        self._cancelled = True

    @override
    def run(self) -> None:
        started: float = time.perf_counter()
        try:
            result: Result = self._process()
        except CancelledError:
            self.cancelled.emit()
        except ContainerError as error:
            self.failed.emit(str(error))
        except OSError as error:
            self.failed.emit(f"не удалось обработать файл: {error.strerror or error}")
        else:
            self.completed.emit(result, time.perf_counter() - started)

    def _process(self) -> Result:
        if self._decrypting:
            return decrypt_file(
                self._source,
                self._target,
                self._password,
                on_progress=self.progressed.emit,
                is_cancelled=lambda: self._cancelled,
            )
        return encrypt_file(
            self._source,
            self._target,
            self._password,
            on_progress=self.progressed.emit,
            is_cancelled=lambda: self._cancelled,
        )
