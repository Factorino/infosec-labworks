from typing import ClassVar, Final, override

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QFontMetrics, QGuiApplication, QMouseEvent, QTextOption
from PySide6.QtWidgets import QGroupBox, QPlainTextEdit, QVBoxLayout, QWidget

from infosec.gui.style import monospace_font


_PLACEHOLDER: Final[str] = "не вычислен"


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


class DigestView(QGroupBox):
    copied: ClassVar[Signal] = Signal(str)

    def __init__(self, digest_size: int, parent: QWidget | None = None) -> None:
        super().__init__(f"streebog{digest_size * 8}", parent)
        self._digest_size: int = digest_size
        self._digest: bytes | None = None
        self._standard: bool = False

        self._value: _CopyableValue = _CopyableValue()
        self._value.clicked.connect(self._copy_to_clipboard)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 6)
        layout.addWidget(self._value)
        self._refresh()

    @property
    def digest_size(self) -> int:
        return self._digest_size

    def set_digest(self, digest: bytes | None) -> None:
        self._digest = digest
        self._refresh()

    def set_standard_notation(self, standard: bool) -> None:
        self._standard = standard
        self._refresh()

    def _text(self) -> str:
        if self._digest is None:
            return _PLACEHOLDER
        return self._digest[::-1].hex() if self._standard else self._digest.hex()

    def _refresh(self) -> None:
        empty: bool = self._digest is None
        font: QFont = self._value.font()
        font.setItalic(empty)
        self._value.setFont(font)
        self._value.setPlainText(self._text())
        self._value.setToolTip("" if empty else "нажмите, чтобы скопировать")

    def _copy_to_clipboard(self) -> None:
        if self._digest is None:
            return
        QGuiApplication.clipboard().setText(self._text())
        self.copied.emit(f"Хэш streebog{self._digest_size * 8} скопирован в буфер обмена")
