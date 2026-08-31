"""Вкладка «Справка»: описание алгоритма и порядок работы с программой."""

from PySide6.QtWidgets import QTextBrowser, QVBoxLayout, QWidget

from infosec.gui.texts import ALGORITHM_HELP, USAGE_HELP


class HelpPage(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        browser = QTextBrowser()
        browser.setOpenExternalLinks(True)
        browser.setHtml(ALGORITHM_HELP + USAGE_HELP)

        layout = QVBoxLayout(self)
        layout.addWidget(browser)
