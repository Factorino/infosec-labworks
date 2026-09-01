from typing import ClassVar, Final, override

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QFontMetrics, QGuiApplication, QMouseEvent, QTextOption
from PySide6.QtWidgets import QGroupBox, QPlainTextEdit, QVBoxLayout, QWidget

from infosec.gui.style import monospace_font


_PLACEHOLDER: Final[str] = "—"


class _CopyableValue(QPlainTextEdit):
    clicked: ClassVar[Signal] = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setReadOnly(True)
        self.setFont(monospace_font())
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)
        self.setWordWrapMode(QTextOption.WrapMode.WrapAnywhere)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.document().documentLayout().documentSizeChanged.connect(self._fit_height)
        self._fit_height()

    def _fit_height(self) -> None:
        metrics = QFontMetrics(self.font())
        lines: int = max(1, int(self.document().size().height()))
        margin: int = int(self.document().documentMargin())
        self.setFixedHeight(lines * metrics.lineSpacing() + 2 * margin + 2 * self.frameWidth())

    @override
    def mouseReleaseEvent(self, e: QMouseEvent) -> None:
        if e.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mouseReleaseEvent(e)


class ValueView(QGroupBox):
    copied: ClassVar[Signal] = Signal(str)

    def __init__(self, title: str, name: str, parent: QWidget | None = None) -> None:
        super().__init__(title, parent)
        self._name: str = name
        self._value: bytes | None = None

        self._field: _CopyableValue = _CopyableValue()
        self._field.clicked.connect(self._copy_to_clipboard)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 6)
        layout.addWidget(self._field)
        self._refresh()

    def set_value(self, value: bytes | None) -> None:
        self._value = value
        self._refresh()

    def _refresh(self) -> None:
        font: QFont = self._field.font()
        font.setItalic(self._value is None)
        self._field.setFont(font)
        self._field.setPlainText(_PLACEHOLDER if self._value is None else self._value.hex())
        self._field.setToolTip("" if self._value is None else "нажмите, чтобы скопировать")

    def _copy_to_clipboard(self) -> None:
        if self._value is None:
            return
        QGuiApplication.clipboard().setText(self._value.hex())
        self.copied.emit(f"{self._name} скопирована в буфер обмена")
