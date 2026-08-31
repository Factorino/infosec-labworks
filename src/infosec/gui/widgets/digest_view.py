"""Панель с одним хэш-кодом: обе записи и кнопка копирования."""

from PySide6.QtCore import Qt
from PySide6.QtGui import QFontMetrics, QGuiApplication, QTextOption
from PySide6.QtWidgets import (
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from infosec.gui.style import monospace_font


#: Сколько строк моноширинного текста показывать: 512-битный хэш в узком окне
#: переносится, и обрезать его не хочется.
_VISIBLE_LINES = 2


class DigestView(QGroupBox):
    """Показывает хэш в инструментальной записи и в записи стандарта."""

    def __init__(self, digest_size: int, parent: QWidget | None = None) -> None:
        super().__init__(f"Хэш-код {digest_size * 8} бит (streebog{digest_size * 8})", parent)
        self._digest_size = digest_size

        self._value = QPlainTextEdit()
        self._value.setReadOnly(True)
        self._value.setFont(monospace_font())
        self._value.setPlaceholderText("не вычислен")
        self._value.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)
        self._value.setWordWrapMode(QTextOption.WrapMode.WrapAnywhere)
        self._value.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        line_height = QFontMetrics(self._value.font()).lineSpacing()
        self._value.setFixedHeight(line_height * _VISIBLE_LINES + 12)

        self._copy = QPushButton("Копировать")
        self._copy.setEnabled(False)
        self._copy.clicked.connect(self._copy_to_clipboard)

        self._standard = QLabel()
        self._standard.setFont(monospace_font(-1))
        self._standard.setWordWrap(True)
        self._standard.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self._standard.setStyleSheet("color: palette(mid);")

        buttons = QVBoxLayout()
        buttons.addWidget(self._copy)
        buttons.addStretch(1)

        row = QHBoxLayout()
        row.addWidget(self._value, 1)
        row.addLayout(buttons)

        layout = QVBoxLayout(self)
        layout.addLayout(row)
        layout.addWidget(self._standard)

    @property
    def digest_size(self) -> int:
        return self._digest_size

    def set_digest(self, digest: bytes | None) -> None:
        if digest is None:
            self._value.clear()
            self._standard.clear()
            self._copy.setEnabled(False)
            return
        self._value.setPlainText(digest.hex())
        self._standard.setText(f"в записи стандарта: {digest[::-1].hex()}")
        self._copy.setEnabled(True)

    def digest_text(self) -> str:
        return self._value.toPlainText()

    def _copy_to_clipboard(self) -> None:
        clipboard = QGuiApplication.clipboard()
        if clipboard is not None:
            clipboard.setText(self.digest_text())
