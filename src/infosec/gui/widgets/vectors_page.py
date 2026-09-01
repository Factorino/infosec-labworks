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
from infosec.magma.vectors import CheckResult, run_self_check


_COLUMNS: Final[tuple[str, ...]] = (
    "Контрольный пример",
    "Итог",
    "Результат программы",
    "Эталон",
)
_VALUE_COLUMNS: Final[tuple[int, ...]] = (2, 3)
_VALUE_WIDTH: Final[int] = 200
_PASSED_COLOR: Final[str] = "#1b7f3a"
_FAILED_COLOR: Final[str] = "#b3261e"


class VectorsPage(QWidget):
    status_message: ClassVar[Signal] = Signal(str)
    trace_requested: ClassVar[Signal] = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._results: tuple[CheckResult, ...] = ()

        note: QLabel = hint_label(
            "Проверяются все части работы: блочное шифрование, режим гаммирования "
            "с обратной связью, имитовставка и выработка ключа из пароля. Эталоны "
            "взяты из приложений стандартов; там, где стандарт примера не приводит, "
            "значение сверено с посторонней реализацией.",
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
        for column in _VALUE_COLUMNS:
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.Interactive)
            self._table.setColumnWidth(column, _VALUE_WIDTH)
        header.setStretchLastSection(True)

        self._summary: QLabel = QLabel()

        trace = QPushButton("Разбор одного цикла…")
        trace.setToolTip("пошаговый расчёт одного цикла гаммирования с обратной связью")
        trace.clicked.connect(self.trace_requested)
        repeat = QPushButton("Пересчитать")
        repeat.clicked.connect(self._run_self_check)
        export = QPushButton("Сохранить таблицу…")
        export.clicked.connect(self._export)

        row = QHBoxLayout()
        row.addWidget(self._summary, 1)
        row.addWidget(trace)
        row.addWidget(repeat)
        row.addWidget(export)

        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.addWidget(note)
        layout.addWidget(self._table, 1)
        layout.addLayout(row)
        self._run_self_check()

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
                verdict,
                QTableWidgetItem(result.actual),
                QTableWidgetItem(result.vector.expected),
            )
            cells[0].setToolTip(
                f"{result.vector.description}\nИсточник эталона: {result.vector.source}",
            )
            for column, item in enumerate(cells):
                if column in _VALUE_COLUMNS:
                    item.setFont(mono)
                    item.setToolTip(item.text())
                self._table.setItem(row, column, item)
        passed: int = sum(1 for result in self._results if result.passed)
        self._summary.setText(f"Совпало {passed} из {len(self._results)} проверок.")
        if self._results:
            self._table.selectRow(0)
        self.status_message.emit(f"Самопроверка: {passed} из {len(self._results)}")

    def _export(self) -> None:
        name, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить таблицу сверки",
            "magma-self-check.txt",
            "Текстовые файлы (*.txt);;Все файлы (*)",
        )
        if not name:
            return
        lines: list[str] = ["Сверка реализации ГОСТ Р 34.12-2018 с контрольными примерами", ""]
        for result in self._results:
            lines.extend(
                (
                    f"{result.vector.name} — {result.vector.description}",
                    f"  источник эталона: {result.vector.source}",
                    f"  программа:        {result.actual}",
                    f"  эталон:           {result.vector.expected}",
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
