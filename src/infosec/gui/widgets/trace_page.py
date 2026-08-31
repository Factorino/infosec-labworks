"""Вкладка «Один цикл»: пошаговый разбор первого вызова g_N."""

from pathlib import Path

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from infosec.gui.formatting import format_trace
from infosec.gui.style import monospace_font
from infosec.hashing.constants import BLOCK_SIZE
from infosec.hashing.digest import DIGEST_SIZES
from infosec.hashing.trace import trace_first_block
from infosec.hashing.vectors import TEST_VECTORS


_FILE_SOURCE = "file"


class TracePage(QWidget):
    """Показывает промежуточные значения одного цикла — материал для отчёта."""

    status_message = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._path: Path | None = None
        self._text = ""

        hint = QLabel(
            "Разбирается первый цикл сжатия: вычисление ключа K = LPS(h ⊕ N), "
            "полная итерация 1 шифрования E(K, m), состояния после итераций 2–12 "
            "и результат g_N. Раскладка повторяет пример раздела 10 стандарта, "
            "поэтому значения можно сверять с ним построчно.",
        )
        hint.setWordWrap(True)
        hint.setStyleSheet("color: palette(mid);")

        self._source = QComboBox()
        self._source.addItem("Выбранный файл (первые 64 байта)", _FILE_SOURCE)
        for index, vector in enumerate(TEST_VECTORS):
            self._source.addItem(f"Контрольный пример: {vector.name}", index)
        self._source.setCurrentIndex(1)

        self._size = QComboBox()
        for size in DIGEST_SIZES:
            self._size.addItem(f"{size * 8} бит", size)

        build = QPushButton("Показать разбор")
        build.clicked.connect(self._build)
        self._save_button = QPushButton("Сохранить разбор…")
        self._save_button.setEnabled(False)
        self._save_button.clicked.connect(self._save)

        row = QHBoxLayout()
        row.addWidget(QLabel("Данные:"))
        row.addWidget(self._source, 1)
        row.addWidget(QLabel("Длина хэш-кода:"))
        row.addWidget(self._size)
        row.addWidget(build)
        row.addWidget(self._save_button)

        self._output = QPlainTextEdit()
        self._output.setReadOnly(True)
        self._output.setFont(monospace_font(-1))
        self._output.setPlaceholderText("нажмите «Показать разбор»")
        self._output.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)

        layout = QVBoxLayout(self)
        layout.addWidget(hint)
        layout.addLayout(row)
        layout.addWidget(self._output, 1)

    def set_file(self, path: Path) -> None:
        self._path = path
        self._source.setItemText(0, f"Выбранный файл: {path.name} (первые 64 байта)")

    def _read_source(self) -> tuple[bytes, str] | None:
        data = self._source.currentData()
        if data != _FILE_SOURCE:
            vector = TEST_VECTORS[int(data)]
            return vector.message[:BLOCK_SIZE], f"контрольный пример {vector.name}"
        if self._path is None:
            QMessageBox.information(
                self,
                "Файл не выбран",
                "Выберите файл на вкладке «Хэширование» или разберите контрольный пример.",
            )
            return None
        try:
            with self._path.open("rb") as stream:
                return stream.read(BLOCK_SIZE), f"файл {self._path.name}"
        except OSError as error:
            QMessageBox.critical(self, "Ошибка", f"Не удалось прочитать файл: {error.strerror}")
            return None

    def _build(self) -> None:
        source = self._read_source()
        if source is None:
            return
        data, description = source
        trace = trace_first_block(
            data,
            digest_size=int(self._size.currentData()),
            source=description,
        )
        self._text = format_trace(trace)
        self._output.setPlainText(self._text)
        self._save_button.setEnabled(True)
        self.status_message.emit(f"Разобран один цикл: {description}")

    def _save(self) -> None:
        if not self._text:
            return
        name, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить разбор цикла",
            "streebog-round.txt",
            "Текстовые файлы (*.txt);;Все файлы (*)",
        )
        if not name:
            return
        try:
            Path(name).write_text(self._text, encoding="utf-8")
        except OSError as error:
            QMessageBox.critical(self, "Ошибка", f"Не удалось записать файл: {error.strerror}")
            return
        self.status_message.emit(f"Разбор сохранён в {Path(name).name}")
