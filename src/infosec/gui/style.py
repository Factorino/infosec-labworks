from PySide6.QtGui import QFont, QFontDatabase
from PySide6.QtWidgets import QLabel


def monospace_font(point_size_delta: int = 0) -> QFont:
    font: QFont = QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont)
    if point_size_delta:
        font.setPointSize(max(6, font.pointSize() + point_size_delta))
    return font


def hint_label(text: str) -> QLabel:
    label = QLabel(text)
    label.setWordWrap(True)
    font: QFont = label.font()
    font.setPointSize(font.pointSize() + 1)
    label.setFont(font)
    return label
