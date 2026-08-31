"""Вкладка «Сверка»: хэш произвольной строки и прогон контрольных примеров."""

from pathlib import Path

from PySide6.QtCore import Signal
from PySide6.QtGui import QBrush, QColor
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from infosec.gui.style import monospace_font
from infosec.gui.widgets.digest_view import DigestView
from infosec.hashing.digest import DIGEST_SIZES, Streebog
from infosec.hashing.vectors import CheckResult, run_self_check


_ENCODINGS: tuple[tuple[str, str], ...] = (
    ("UTF-8", "utf-8"),
    ("Windows-1251", "cp1251"),
)

_COLUMNS = ("Контрольный пример", "Длина", "Итог", "Результат программы", "Эталон")
_DIGEST_COLUMNS = (3, 4)
_PASSED_COLOR = "#1b7f3a"
_FAILED_COLOR = "#b3261e"


class VerifyPage(QWidget):
    """Позволяет сверить реализацию со сторонними инструментами и со стандартом."""

    status_message = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._views: dict[int, DigestView] = {}
        self._results: tuple[CheckResult, ...] = ()

        layout = QVBoxLayout(self)
        layout.addWidget(self._build_text_group())
        layout.addWidget(self._build_vectors_group(), 1)
        self._run_self_check()

    # --- строка ----------------------------------------------------------------

    def _build_text_group(self) -> QGroupBox:
        group = QGroupBox("Хэш произвольной строки")
        hint = QLabel(
            "Удобно сравнивать с общедоступными онлайн-калькуляторами: "
            "введите ту же строку там и сопоставьте результат.",
        )
        hint.setWordWrap(True)
        hint.setStyleSheet("color: palette(mid);")

        self._text = QPlainTextEdit()
        self._text.setPlaceholderText("текст, хэш которого нужно посчитать")
        self._text.setMaximumHeight(90)

        self._encoding = QComboBox()
        for title, codec in _ENCODINGS:
            self._encoding.addItem(title, codec)

        button = QPushButton("Вычислить")
        button.clicked.connect(self._hash_text)

        row = QHBoxLayout()
        row.addWidget(QLabel("Кодировка:"))
        row.addWidget(self._encoding)
        row.addStretch(1)
        row.addWidget(button)

        layout = QVBoxLayout(group)
        layout.addWidget(hint)
        layout.addWidget(self._text)
        layout.addLayout(row)
        for size in DIGEST_SIZES:
            view = DigestView(size)
            self._views[size] = view
            layout.addWidget(view)
        return group

    def _hash_text(self) -> None:
        codec = str(self._encoding.currentData())
        try:
            data = self._text.toPlainText().encode(codec)
        except UnicodeEncodeError as error:
            QMessageBox.warning(
                self,
                "Строка не кодируется",
                f"Символ «{error.object[error.start : error.end]}» "
                f"не представим в кодировке {codec}.",
            )
            return
        for size, view in self._views.items():
            view.set_digest(Streebog(data, digest_size=size).digest())
        self.status_message.emit(f"Посчитан хэш строки ({len(data)} байт, {codec})")

    # --- контрольные примеры ---------------------------------------------------

    def _build_vectors_group(self) -> QGroupBox:
        group = QGroupBox("Контрольные примеры")
        note = QLabel(
            "Примеры M1 и M2 взяты из раздела 10 стандарта (RFC 6986); эталон для "
            "пустого сообщения — из общедоступных инструментов (openssl gost-engine, "
            "библиотека gostcrypto). Хэши приведены в инструментальной записи.",
        )
        note.setWordWrap(True)
        note.setStyleSheet("color: palette(mid);")

        self._table = QTableWidget(0, len(_COLUMNS))
        self._table.setHorizontalHeaderLabels(_COLUMNS)
        self._table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.verticalHeader().setVisible(False)
        header = self._table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        header.setStretchLastSection(True)

        self._summary = QLabel()

        export = QPushButton("Сохранить таблицу…")
        export.clicked.connect(self._export)
        repeat = QPushButton("Пересчитать")
        repeat.clicked.connect(self._run_self_check)

        row = QHBoxLayout()
        row.addWidget(self._summary, 1)
        row.addWidget(repeat)
        row.addWidget(export)

        layout = QVBoxLayout(group)
        layout.addWidget(note)
        layout.addWidget(self._table, 1)
        layout.addLayout(row)
        return group

    def _run_self_check(self) -> None:
        self._results = run_self_check()
        self._table.setRowCount(len(self._results))
        mono = monospace_font(-1)
        for row, result in enumerate(self._results):
            verdict = QTableWidgetItem("совпадает" if result.passed else "РАСХОЖДЕНИЕ")
            verdict.setForeground(
                QBrush(QColor(_PASSED_COLOR if result.passed else _FAILED_COLOR)),
            )
            cells = (
                QTableWidgetItem(result.vector.name),
                QTableWidgetItem(f"{result.digest_size * 8} бит"),
                verdict,
                QTableWidgetItem(result.actual),
                QTableWidgetItem(result.expected),
            )
            cells[0].setToolTip(f"{result.vector.description}\nИсточник: {result.vector.source}")
            for column, item in enumerate(cells):
                if column in _DIGEST_COLUMNS:
                    item.setFont(mono)
                    item.setToolTip(item.text())
                self._table.setItem(row, column, item)
        passed = sum(1 for result in self._results if result.passed)
        self._summary.setText(f"Совпало {passed} из {len(self._results)} проверок.")
        self.status_message.emit(f"Самопроверка: {passed} из {len(self._results)}")

    def _export(self) -> None:
        name, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить таблицу сверки",
            "streebog-self-check.txt",
            "Текстовые файлы (*.txt);;Все файлы (*)",
        )
        if not name:
            return
        lines = ["Сверка реализации ГОСТ Р 34.11-2012 с контрольными примерами", ""]
        for result in self._results:
            lines.extend(
                (
                    f"{result.vector.name} — {result.vector.description}",
                    f"  источник эталона: {result.vector.source}",
                    f"  длина хэша:       {result.digest_size * 8} бит",
                    f"  программа:        {result.actual}",
                    f"  эталон:           {result.expected}",
                    f"  итог:             {'совпадает' if result.passed else 'РАСХОЖДЕНИЕ'}",
                    "",
                ),
            )
        try:
            Path(name).write_text("\n".join(lines), encoding="utf-8")
        except OSError as error:
            QMessageBox.critical(self, "Ошибка", f"Не удалось записать файл: {error.strerror}")
            return
        self.status_message.emit(f"Таблица сверки сохранена в {Path(name).name}")
