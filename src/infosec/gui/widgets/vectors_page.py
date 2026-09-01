from pathlib import Path
from typing import ClassVar, Final

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QBrush, QColor, QFont
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFileDialog,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from infosec.gui.style import hint_label, monospace_font
from infosec.hashing.vectors import TEST_VECTORS, CheckResult, run_self_check


_COLUMNS: Final[tuple[str, ...]] = (
    "Контрольный пример",
    "Длина",
    "Итог",
    "Результат программы",
    "Эталон",
)
_DIGEST_COLUMNS: Final[tuple[int, ...]] = (3, 4)
_DIGEST_WIDTH: Final[int] = 220
_PASSED_COLOR: Final[str] = "#1b7f3a"
_FAILED_COLOR: Final[str] = "#b3261e"


class VectorsPage(QWidget):
    status_message: ClassVar[Signal] = Signal(str)
    trace_requested: ClassVar[Signal] = Signal(int, int)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._results: tuple[CheckResult, ...] = ()

        note: QLabel = hint_label(
            "Примеры M1 и M2 взяты из раздела 10 стандарта (RFC 6986); эталон для "
            "пустого сообщения — из общедоступных инструментов (openssl gost-engine, "
            "библиотека gostcrypto). Хэши приведены в инструментальной записи.",
        )

        self._table: QTableWidget = QTableWidget(0, len(_COLUMNS))
        self._table.setHorizontalHeaderLabels(_COLUMNS)
        self._table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self._table.setTextElideMode(Qt.TextElideMode.ElideRight)
        self._table.verticalHeader().setVisible(False)
        header: QHeaderView = self._table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        for column in _DIGEST_COLUMNS:
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.Interactive)
            self._table.setColumnWidth(column, _DIGEST_WIDTH)
        header.setStretchLastSection(True)
        self._table.itemSelectionChanged.connect(self._sync_trace_button)
        self._table.itemDoubleClicked.connect(self._request_trace)

        self._summary: QLabel = QLabel()

        self._trace_button: QPushButton = QPushButton("Разбор одного цикла…")
        self._trace_button.setToolTip("пошаговый расчёт g_N для выбранной строки таблицы")
        self._trace_button.clicked.connect(self._request_trace)
        repeat = QPushButton("Пересчитать")
        repeat.clicked.connect(self._run_self_check)
        export = QPushButton("Сохранить таблицу…")
        export.clicked.connect(self._export)

        row = QHBoxLayout()
        row.addWidget(self._summary, 1)
        row.addWidget(self._trace_button)
        row.addWidget(repeat)
        row.addWidget(export)

        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.addWidget(note)
        layout.addWidget(self._table, 1)
        layout.addLayout(row)
        self._run_self_check()

    def _selected(self) -> CheckResult | None:
        row: int = self._table.currentRow()
        return self._results[row] if 0 <= row < len(self._results) else None

    def _sync_trace_button(self) -> None:
        self._trace_button.setEnabled(self._selected() is not None)

    def _request_trace(self) -> None:
        result: CheckResult | None = self._selected()
        if result is not None:
            self.trace_requested.emit(TEST_VECTORS.index(result.vector), result.digest_size)

    def _run_self_check(self) -> None:
        self._results = run_self_check()
        self._table.setRowCount(len(self._results))
        mono: QFont = monospace_font(-1)
        for row, result in enumerate(self._results):
            verdict = QTableWidgetItem("совпадает" if result.passed else "РАСХОЖДЕНИЕ")
            verdict.setForeground(
                QBrush(QColor(_PASSED_COLOR if result.passed else _FAILED_COLOR)),
            )
            cells: tuple[QTableWidgetItem, ...] = (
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
        passed: int = sum(1 for result in self._results if result.passed)
        self._summary.setText(f"Совпало {passed} из {len(self._results)} проверок.")
        if self._results:
            self._table.selectRow(0)
        self._sync_trace_button()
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
        lines: list[str] = ["Сверка реализации ГОСТ Р 34.11-2012 с контрольными примерами", ""]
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
