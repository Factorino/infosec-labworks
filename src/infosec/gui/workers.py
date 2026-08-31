"""Фоновое вычисление хэша: длинный файл не должен подвешивать окно."""

from collections.abc import Mapping, Sequence
from pathlib import Path
import time
from typing import override

from PySide6.QtCore import QThread, Signal

from infosec.hashing.digest import HashingCancelledError, hash_file


class HashWorker(QThread):
    """Читает файл в отдельном потоке и сообщает о ходе работы сигналами."""

    #: Сколько байтов файла уже обработано.
    progressed = Signal(int)
    #: Отображение «длина хэша в байтах -> хэш» и затраченное время в секундах.
    completed = Signal(object, float)
    #: Текст ошибки, если файл не удалось прочитать.
    failed = Signal(str)
    #: Вычисление прервано пользователем.
    cancelled = Signal()

    def __init__(self, path: Path, digest_sizes: Sequence[int]) -> None:
        super().__init__()
        self._path = path
        self._digest_sizes = tuple(digest_sizes)
        self._cancelled = False

    def cancel(self) -> None:
        self._cancelled = True

    @override
    def run(self) -> None:
        started = time.perf_counter()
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
