from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import ClassVar, Final

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QRadioButton,
    QVBoxLayout,
    QWidget,
)

from infosec.checksums import (
    CHECKSUM_SUFFIX,
    ChecksumFormatError,
    ChecksumRecord,
    NoChecksumRecordsError,
    compare,
    parse_checksums,
    render_checksums,
)
from infosec.gui.formatting import format_duration, format_size, format_speed
from infosec.gui.widgets.digest_view import DigestView
from infosec.gui.workers import HashWorker
from infosec.hashing.digest import DIGEST_SIZES, Streebog


_ENCODINGS: Final[tuple[tuple[str, str], ...]] = (
    ("UTF-8", "utf-8"),
    ("Windows-1251", "cp1251"),
)

_ANY_FILE_FILTER: Final[str] = (
    "Все файлы (*);;"
    "Документы (*.doc *.docx *.odt *.rtf *.pdf);;"
    "Таблицы (*.xls *.xlsx *.ods *.csv);;"
    "Изображения (*.png *.jpg *.jpeg *.bmp *.gif)"
)


class HashPage(QWidget):
    status_message: ClassVar[Signal] = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._path: Path | None = None
        self._digests: dict[int, bytes] = {}
        self._worker: HashWorker | None = None
        self._total: int = 1
        self._views: dict[int, DigestView] = {}
        self._boxes: dict[int, QCheckBox] = {}

        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.addLayout(self._build_source_row())
        layout.addWidget(self._build_file_row())
        layout.addWidget(self._build_text_edit())
        layout.addWidget(self._build_info())
        layout.addLayout(self._build_run_row())
        layout.addWidget(self._build_progress())
        layout.addLayout(self._build_result_row())
        for size in DIGEST_SIZES:
            view = DigestView(size)
            view.copied.connect(self.status_message)
            self._views[size] = view
            layout.addWidget(view)
        layout.addStretch(1)
        self._reset_results()

    def _build_source_row(self) -> QHBoxLayout:
        self._file_mode: QRadioButton = QRadioButton("Файл")
        self._file_mode.setChecked(True)
        self._file_mode.toggled.connect(self._on_mode_changed)
        text_mode = QRadioButton("Строка")
        self._mode_group: QButtonGroup = QButtonGroup(self)
        self._mode_group.addButton(self._file_mode)
        self._mode_group.addButton(text_mode)

        self._encoding: QComboBox = QComboBox()
        for title, codec in _ENCODINGS:
            self._encoding.addItem(title, codec)
        self._encoding.setVisible(False)
        self._encoding_label: QLabel = QLabel("Кодировка:")
        self._encoding_label.setVisible(False)

        row = QHBoxLayout()
        row.addWidget(QLabel("Хэшировать:"))
        row.addWidget(self._file_mode)
        row.addWidget(text_mode)
        row.addStretch(1)
        row.addWidget(self._encoding_label)
        row.addWidget(self._encoding)
        return row

    def _build_file_row(self) -> QWidget:
        self._path_field: QLineEdit = QLineEdit()
        self._path_field.setReadOnly(True)
        self._path_field.setPlaceholderText("файл не выбран — «Обзор…» или перетащите в окно")
        browse = QPushButton("Обзор…")
        browse.clicked.connect(self.choose_file)

        self._file_row: QWidget = QWidget()
        row = QHBoxLayout(self._file_row)
        row.setContentsMargins(0, 0, 0, 0)
        row.addWidget(self._path_field, 1)
        row.addWidget(browse)
        return self._file_row

    def _build_text_edit(self) -> QPlainTextEdit:
        self._text: QPlainTextEdit = QPlainTextEdit()
        self._text.setPlaceholderText("текст, хэш которого нужно посчитать")
        self._text.setFixedHeight(64)
        self._text.setVisible(False)
        self._text.textChanged.connect(self._reset_results)
        return self._text

    def _build_info(self) -> QLabel:
        self._info: QLabel = QLabel("—")
        return self._info

    def _build_run_row(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.addWidget(QLabel("Длина хэш-кода:"))
        for size in DIGEST_SIZES:
            box = QCheckBox(f"{size * 8} бит")
            box.setChecked(True)
            box.toggled.connect(self._on_sizes_changed)
            self._boxes[size] = box
            row.addWidget(box)
        row.addStretch(1)

        self._run_button: QPushButton = QPushButton("Вычислить")
        self._run_button.setDefault(True)
        self._run_button.clicked.connect(self.start)
        self._cancel_button: QPushButton = QPushButton("Отмена")
        self._cancel_button.clicked.connect(self._cancel)
        row.addWidget(self._run_button)
        row.addWidget(self._cancel_button)
        return row

    def _build_progress(self) -> QProgressBar:
        self._progress: QProgressBar = QProgressBar()
        self._progress.setRange(0, 100)
        self._progress.setVisible(False)
        return self._progress

    def _build_result_row(self) -> QHBoxLayout:
        self._tool_notation: QRadioButton = QRadioButton("инструментальная")
        self._tool_notation.setChecked(True)
        self._tool_notation.setToolTip("порядок байтов openssl и онлайн-калькуляторов")
        self._tool_notation.toggled.connect(self._on_notation_changed)
        standard = QRadioButton("стандарта")
        self._notation_group: QButtonGroup = QButtonGroup(self)
        self._notation_group.addButton(self._tool_notation)
        self._notation_group.addButton(standard)
        standard.setToolTip("порядок байтов примеров раздела 10 стандарта")

        self._save_button: QPushButton = QPushButton("Сохранить…")
        self._save_button.setToolTip("записать хэши файла в текстовый файл рядом с исходным")
        self._save_button.clicked.connect(self._save)
        self._verify_button: QPushButton = QPushButton("Проверить…")
        self._verify_button.setToolTip("сравнить хэши файла с ранее сохранёнными")
        self._verify_button.clicked.connect(self._verify)

        row = QHBoxLayout()
        row.addWidget(QLabel("Запись:"))
        row.addWidget(self._tool_notation)
        row.addWidget(standard)
        row.addStretch(1)
        row.addWidget(self._save_button)
        row.addWidget(self._verify_button)
        return row

    @property
    def path(self) -> Path | None:
        return self._path

    def selected_sizes(self) -> Sequence[int]:
        return tuple(size for size, box in self._boxes.items() if box.isChecked())

    def set_file(self, path: Path) -> None:
        self._path = path
        self._file_mode.setChecked(True)
        self._path_field.setText(str(path))
        self._path_field.setCursorPosition(0)
        self._reset_results()

    def choose_file(self) -> None:
        start: str = str(self._path.parent) if self._path else ""
        name, _ = QFileDialog.getOpenFileName(self, "Выберите файл", start, _ANY_FILE_FILTER)
        if name:
            self.set_file(Path(name))

    def _on_mode_changed(self) -> None:
        text_mode: bool = not self._file_mode.isChecked()
        self._file_row.setVisible(not text_mode)
        self._text.setVisible(text_mode)
        self._encoding.setVisible(text_mode)
        self._encoding_label.setVisible(text_mode)
        self._reset_results()

    def _on_sizes_changed(self, checked: bool) -> None:
        if not checked and not self.selected_sizes():
            sender = self.sender()
            if isinstance(sender, QCheckBox):
                sender.setChecked(True)
                return
        self._reset_results()

    def _on_notation_changed(self) -> None:
        standard: bool = not self._tool_notation.isChecked()
        for view in self._views.values():
            view.set_standard_notation(standard)

    def _reset_results(self) -> None:
        self._digests.clear()
        for view in self._views.values():
            view.set_digest(None)
        self._progress.setValue(0)
        self._progress.setVisible(False)
        self._update_info()
        self._sync_actions()

    def _update_info(self) -> None:
        if not self._file_mode.isChecked():
            length: int = len(self._encoded_text() or b"")
            self._info.setText(f"Строка: {length} байт в {self._codec()}")
            return
        if self._path is None:
            self._info.setText("Файл не выбран")
            return
        try:
            size: int = self._path.stat().st_size
        except OSError as error:
            self._info.setText(f"не удалось прочитать сведения о файле: {error.strerror}")
            return
        note: str = "" if size >= 1024 else "  ⚠ меньше 1 кБ"
        self._info.setText(f"{self._path.name} — {format_size(size)}{note}")

    def _sync_actions(self) -> None:
        running: bool = self._worker is not None
        file_mode: bool = self._file_mode.isChecked()
        ready: bool = self._path is not None if file_mode else bool(self._text.toPlainText())
        self._run_button.setEnabled(ready and not running)
        self._cancel_button.setEnabled(running)
        self._cancel_button.setVisible(running)
        has_file_digests: bool = bool(self._digests) and file_mode and not running
        self._save_button.setEnabled(has_file_digests)
        self._verify_button.setEnabled(has_file_digests)
        for size, view in self._views.items():
            view.setVisible(size in self.selected_sizes())

    def _codec(self) -> str:
        return str(self._encoding.currentData())

    def _encoded_text(self) -> bytes | None:
        try:
            return self._text.toPlainText().encode(self._codec())
        except UnicodeEncodeError:
            return None

    def start(self) -> None:
        if self._worker is not None:
            return
        if self._file_mode.isChecked():
            self._start_file()
        else:
            self._hash_text()

    def _hash_text(self) -> None:
        data: bytes | None = self._encoded_text()
        if data is None:
            QMessageBox.warning(
                self,
                "Строка не кодируется",
                f"В строке есть символ, не представимый в кодировке {self._codec()}.",
            )
            return
        self._digests = {
            size: Streebog(data, digest_size=size).digest() for size in self.selected_sizes()
        }
        for size, digest in self._digests.items():
            self._views[size].set_digest(digest)
        self._sync_actions()
        self.status_message.emit(f"Посчитан хэш строки ({len(data)} байт, {self._codec()})")

    def _start_file(self) -> None:
        if self._path is None:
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
        self._progress.setVisible(True)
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
        self._progress.setVisible(False)
        self.status_message.emit(
            f"Готово за {format_duration(elapsed)} ({format_speed(self._total, elapsed)})",
        )

    def _on_failed(self, message: str) -> None:
        self._progress.setVisible(False)
        self.status_message.emit("Ошибка чтения файла")
        QMessageBox.critical(self, "Ошибка", message)

    def _on_cancelled(self) -> None:
        self._progress.setVisible(False)
        self.status_message.emit("Вычисление прервано")

    def _on_worker_finished(self) -> None:
        if self._worker is not None:
            self._worker.deleteLater()
        self._worker = None
        self._sync_actions()

    def wait_for_worker(self) -> None:
        if self._worker is not None:
            self._worker.cancel()
            self._worker.wait()

    def _save(self) -> None:
        if self._path is None or not self._digests:
            return
        suggested: Path = self._path.with_name(self._path.name + CHECKSUM_SUFFIX)
        name, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить результат",
            str(suggested),
            f"Файлы хэшей (*{CHECKSUM_SUFFIX});;Текстовые файлы (*.txt);;Все файлы (*)",
        )
        if not name:
            return
        text: str = render_checksums(self._path, self._path.stat().st_size, self._digests)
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
            records: tuple[ChecksumRecord, ...] = parse_checksums(
                Path(name).read_text(encoding="utf-8")
            )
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
        lines: list[str] = [
            f"{algorithm}: {'совпадает' if matched else 'НЕ совпадает'}"
            for algorithm, matched in sorted(outcome.items())
        ]
        if self._path is not None and recorded_name != self._path.name:
            lines.append(
                f"\nВ файле записано имя «{recorded_name}», проверялся «{self._path.name}»."
            )
        text: str = "\n".join(lines)
        if all(outcome.values()):
            QMessageBox.information(self, "Хэш совпал", text)
        else:
            QMessageBox.warning(self, "Хэш не совпал", text)
