"""Мелкие настройки внешнего вида, общие для всех вкладок."""

from PySide6.QtGui import QFont, QFontDatabase


def monospace_font(point_size_delta: int = 0) -> QFont:
    """Системный моноширинный шрифт — им печатаются хэши и состояния."""
    font = QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont)
    if point_size_delta:
        font.setPointSize(max(6, font.pointSize() + point_size_delta))
    return font
