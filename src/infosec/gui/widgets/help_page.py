from typing import TYPE_CHECKING

from PySide6.QtWidgets import QTextBrowser, QVBoxLayout, QWidget

from infosec.gui.texts import ALGORITHM_HELP, USAGE_HELP


if TYPE_CHECKING:
    from PySide6.QtGui import QFont


class HelpPage(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        browser = QTextBrowser()
        browser.setOpenExternalLinks(True)
        font: QFont = browser.font()
        font.setPointSize(font.pointSize() + 1)
        browser.setFont(font)
        browser.setHtml(ALGORITHM_HELP + USAGE_HELP)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(browser)
