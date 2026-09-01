from pathlib import Path
from typing import ClassVar

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QRadioButton,
    QVBoxLayout,
    QWidget,
)

from infosec.magma.kdf import read_passphrase


class PasswordInput(QWidget):
    changed: ClassVar[Signal] = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self._typed_mode: QRadioButton = QRadioButton("с клавиатуры")
        self._typed_mode.setChecked(True)
        self._typed_mode.toggled.connect(self._on_mode_changed)
        file_mode = QRadioButton("из файла")
        self._mode_group: QButtonGroup = QButtonGroup(self)
        self._mode_group.addButton(self._typed_mode)
        self._mode_group.addButton(file_mode)

        mode_row = QHBoxLayout()
        mode_row.setContentsMargins(0, 0, 0, 0)
        mode_row.addWidget(QLabel("Пароль:"))
        mode_row.addWidget(self._typed_mode)
        mode_row.addWidget(file_mode)
        mode_row.addStretch(1)

        self._typed: QLineEdit = QLineEdit()
        self._typed.setEchoMode(QLineEdit.EchoMode.Password)
        self._typed.setPlaceholderText("пароль")
        self._typed.textChanged.connect(self.changed)
        show = QCheckBox("Показать")
        show.toggled.connect(self._on_visibility_changed)

        self._typed_row: QWidget = QWidget()
        typed_row = QHBoxLayout(self._typed_row)
        typed_row.setContentsMargins(0, 0, 0, 0)
        typed_row.addWidget(self._typed, 1)
        typed_row.addWidget(show)

        self._path_field: QLineEdit = QLineEdit()
        self._path_field.setReadOnly(True)
        self._path_field.setPlaceholderText("файл с паролем не выбран")
        self._path_field.textChanged.connect(self.changed)
        browse = QPushButton("Обзор…")
        browse.clicked.connect(self._choose_file)

        self._file_row: QWidget = QWidget()
        file_row = QHBoxLayout(self._file_row)
        file_row.setContentsMargins(0, 0, 0, 0)
        file_row.addWidget(self._path_field, 1)
        file_row.addWidget(browse)
        self._file_row.setVisible(False)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        layout.addLayout(mode_row)
        layout.addWidget(self._typed_row)
        layout.addWidget(self._file_row)

    def is_ready(self) -> bool:
        if self._typed_mode.isChecked():
            return bool(self._typed.text())
        return bool(self._path_field.text())

    def password(self) -> bytes:
        if self._typed_mode.isChecked():
            return self._typed.text().encode()
        return read_passphrase(Path(self._path_field.text()))

    def _on_mode_changed(self) -> None:
        typed: bool = self._typed_mode.isChecked()
        self._typed_row.setVisible(typed)
        self._file_row.setVisible(not typed)
        self.changed.emit()

    def _on_visibility_changed(self, shown: bool) -> None:
        self._typed.setEchoMode(
            QLineEdit.EchoMode.Normal if shown else QLineEdit.EchoMode.Password,
        )

    def _choose_file(self) -> None:
        start: str = str(Path(self._path_field.text()).parent) if self._path_field.text() else ""
        name, _ = QFileDialog.getOpenFileName(
            self,
            "Файл с паролем",
            start,
            "Текстовые файлы (*.txt);;Все файлы (*)",
        )
        if name:
            self._path_field.setText(name)
            self._path_field.setCursorPosition(0)
            self.changed.emit()
