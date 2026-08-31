"""Основная вкладка: выбор файла, вычисление хэша, сохранение и сверка."""

from collections.abc import Mapping, Sequence
from pathlib import Path

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from infosec.checksums import (
    CHECKSUM_SUFFIX,
    ChecksumFormatError,
    NoChecksumRecordsError,
    compare,
    parse_checksums,
    render_checksums,
)
from infosec.gui.formatting import format_duration, format_size, format_speed
from infosec.gui.widgets.digest_view import DigestView
from infosec.gui.workers import HashWorker
from infosec.hashing.digest import DIGEST_SIZES


_SIZE_CHOICES: tuple[tuple[str, tuple[int, ...]], ...] = (
    ("256 и 512 бит", DIGEST_SIZES),
    ("только 256 бит", (32,)),
    ("только 512 бит", (64,)),
)

_ANY_FILE_FILTER = (
    "Все файлы (*);;"
    "Документы (*.doc *.docx *.odt *.rtf *.pdf);;"
    "Таблицы (*.xls *.xlsx *.ods *.csv);;"
    "Изображения (*.png *.jpg *.jpeg *.bmp *.gif)"
)


class HashPage(QWidget):
    """Вкладка «Хэширование»."""

    #: Выбран другой файл; полезно вкладке с разбором цикла.
    file_changed = Signal(object)
    #: Сообщение для строки состояния главного окна.
    status_message = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._path: Path | None = None
        self._digests: dict[int, bytes] = {}
        self._worker: HashWorker | None = None
        self._total: int = 1
        self._views: dict[int, DigestView] = {}

        layout = QVBoxLayout(self)
        layout.addWidget(self._build_file_group())
        layout.addWidget(self._build_run_group())
        for size in DIGEST_SIZES:
            view = DigestView(size)
            self._views[size] = view
            layout.addWidget(view)
        layout.addLayout(self._build_actions())
        layout.addStretch(1)
        self._sync_actions()

    # --- построение интерфейса -------------------------------------------------

    def _build_file_group(self) -> QGroupBox:
        group = QGroupBox("Обрабатываемый файл")
        self._path_field = QLineEdit()
        self._path_field.setReadOnly(True)
        self._path_field.setPlaceholderText(
            "файл не выбран — нажмите «Обзор…» или перетащите сюда"
        )

        browse = QPushButton("Обзор…")
        browse.clicked.connect(self.choose_file)

        self._file_info = QLabel("—")
        self._file_info.setStyleSheet("color: palette(mid);")

        row = QHBoxLayout()
        row.addWidget(self._path_field, 1)
        row.addWidget(browse)

        layout = QVBoxLayout(group)
        layout.addLayout(row)
        layout.addWidget(self._file_info)
        return group

    def _build_run_group(self) -> QGroupBox:
        group = QGroupBox("Вычисление")
        self._size_choice = QComboBox()
        for title, sizes in _SIZE_CHOICES:
            self._size_choice.addItem(title, sizes)
        self._size_choice.currentIndexChanged.connect(self._reset_results)

        self._run_button = QPushButton("Вычислить хэш")
        self._run_button.clicked.connect(self.start)
        self._cancel_button = QPushButton("Отмена")
        self._cancel_button.setEnabled(False)
        self._cancel_button.clicked.connect(self._cancel)

        self._progress = QProgressBar()
        self._progress.setRange(0, 100)
        self._progress.setValue(0)
        self._progress.setTextVisible(True)

        row = QHBoxLayout()
        row.addWidget(QLabel("Длина хэш-кода:"))
        row.addWidget(self._size_choice)
        row.addStretch(1)
        row.addWidget(self._run_button)
        row.addWidget(self._cancel_button)

        layout = QVBoxLayout(group)
        layout.addLayout(row)
        layout.addWidget(self._progress)
        return group

    def _build_actions(self) -> QHBoxLayout:
        self._save_button = QPushButton("Сохранить результат…")
        self._save_button.clicked.connect(self._save)
        self._verify_button = QPushButton("Проверить по файлу…")
        self._verify_button.clicked.connect(self._verify)

        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(self._save_button)
        row.addWidget(self._verify_button)
        return row

    # --- состояние -------------------------------------------------------------

    @property
    def path(self) -> Path | None:
        return self._path

    def selected_sizes(self) -> Sequence[int]:
        data = self._size_choice.currentData()
        return tuple(data) if data else DIGEST_SIZES

    def set_file(self, path: Path) -> None:
        self._path = path
        self._path_field.setText(str(path))
        self._path_field.setCursorPosition(0)
        try:
            stat = path.stat()
        except OSError as error:
            self._file_info.setText(f"не удалось прочитать сведения о файле: {error.strerror}")
        else:
            note = "" if stat.st_size >= 1024 else "  ⚠ меньше 1 кБ"
            self._file_info.setText(f"Размер: {format_size(stat.st_size)}{note}")
        self._reset_results()
        self.file_changed.emit(path)
        self._sync_actions()

    def choose_file(self) -> None:
        start = str(self._path.parent) if self._path else ""
        name, _ = QFileDialog.getOpenFileName(self, "Выберите файл", start, _ANY_FILE_FILTER)
        if name:
            self.set_file(Path(name))

    def _reset_results(self) -> None:
        self._digests.clear()
        for view in self._views.values():
            view.set_digest(None)
        self._progress.setValue(0)
        self._sync_actions()

    def _sync_actions(self) -> None:
        running = self._worker is not None
        self._run_button.setEnabled(self._path is not None and not running)
        self._cancel_button.setEnabled(running)
        self._save_button.setEnabled(bool(self._digests) and not running)
        self._verify_button.setEnabled(bool(self._digests) and not running)
        for size, view in self._views.items():
            view.setVisible(size in self.selected_sizes())

    # --- вычисление ------------------------------------------------------------

    def start(self) -> None:
        if self._path is None or self._worker is not None:
            return
        if not self._path.is_file():
            QMessageBox.warning(self, "Файл недоступен", f"Файл {self._path} не найден.")
            return
        self._reset_results()
        self._total = max(1, self._path.stat().st_size)
        worker = HashWorker(self._path, self.selected_sizes())
        worker.progressed.connect(self._on_progress)
        worker.completed.connect(self._on_completed)
        worker.failed.connect(self._on_failed)
        worker.cancelled.connect(self._on_cancelled)
        worker.finished.connect(self._on_worker_finished)
        self._worker = worker
        self.status_message.emit(f"Хэширование {self._path.name}…")
        self._sync_actions()
        worker.start()

    def _cancel(self) -> None:
        if self._worker is not None:
            self._worker.cancel()

    def _on_progress(self, processed: int) -> None:
        self._progress.setValue(min(100, processed * 100 // self._total))

    def _on_completed(self, digests: Mapping[int, bytes], elapsed: float) -> None:
        self._digests = dict(digests)
        for size, digest in self._digests.items():
            self._views[size].set_digest(digest)
        self._progress.setValue(100)
        self.status_message.emit(
            f"Готово за {format_duration(elapsed)} ({format_speed(self._total, elapsed)})",
        )

    def _on_failed(self, message: str) -> None:
        self._progress.setValue(0)
        self.status_message.emit("Ошибка чтения файла")
        QMessageBox.critical(self, "Ошибка", message)

    def _on_cancelled(self) -> None:
        self._progress.setValue(0)
        self.status_message.emit("Вычисление прервано")

    def _on_worker_finished(self) -> None:
        if self._worker is not None:
            self._worker.deleteLater()
        self._worker = None
        self._sync_actions()

    def wait_for_worker(self) -> None:
        """Останавливает фоновый поток — вызывается при закрытии окна."""
        if self._worker is not None:
            self._worker.cancel()
            self._worker.wait()

    # --- сохранение и сверка ---------------------------------------------------

    def _save(self) -> None:
        if self._path is None or not self._digests:
            return
        suggested = self._path.with_name(self._path.name + CHECKSUM_SUFFIX)
        name, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить результат",
            str(suggested),
            f"Файлы хэшей (*{CHECKSUM_SUFFIX});;Текстовые файлы (*.txt);;Все файлы (*)",
        )
        if not name:
            return
        text = render_checksums(self._path, self._path.stat().st_size, self._digests)
        try:
            Path(name).write_text(text, encoding="utf-8")
        except OSError as error:
            QMessageBox.critical(self, "Ошибка", f"Не удалось записать файл: {error.strerror}")
            return
        self.status_message.emit(f"Результат сохранён в {Path(name).name}")

    def _verify(self) -> None:
        if self._path is None or not self._digests:
            return
        name, _ = QFileDialog.getOpenFileName(
            self,
            "Файл с сохранённым хэшем",
            str(self._path.parent),
            f"Файлы хэшей (*{CHECKSUM_SUFFIX});;Все файлы (*)",
        )
        if not name:
            return
        try:
            records = parse_checksums(Path(name).read_text(encoding="utf-8"))
        except (OSError, ChecksumFormatError, NoChecksumRecordsError) as error:
            QMessageBox.critical(self, "Не удалось прочитать файл", str(error))
            return
        self._show_verification(records[0].filename, compare(records, self._digests))

    def _show_verification(self, recorded_name: str, outcome: Mapping[str, bool]) -> None:
        if not outcome:
            QMessageBox.warning(
                self,
                "Нечего сравнивать",
                "В файле нет хэшей той длины, которая посчитана сейчас. "
                "Выберите другую длину хэш-кода и повторите вычисление.",
            )
            return
        lines = [
            f"{algorithm}: {'совпадает' if matched else 'НЕ совпадает'}"
            for algorithm, matched in sorted(outcome.items())
        ]
        if self._path is not None and recorded_name != self._path.name:
            lines.append(
                f"\nВ файле записано имя «{recorded_name}», проверялся «{self._path.name}»."
            )
        text = "\n".join(lines)
        if all(outcome.values()):
            QMessageBox.information(self, "Хэш совпал", text)
        else:
            QMessageBox.warning(self, "Хэш не совпал", text)
