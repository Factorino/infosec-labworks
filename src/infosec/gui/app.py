from pathlib import Path
import sys

from PySide6.QtWidgets import QApplication

from infosec.gui.main_window import MainWindow
from infosec.gui.widgets.about_page import APP_NAME, GROUP


def run(argv: list[str] | None = None) -> int:
    arguments: list[str] = sys.argv if argv is None else argv
    application = QApplication(arguments)
    application.setApplicationName(APP_NAME)
    application.setApplicationDisplayName(APP_NAME)
    application.setOrganizationName(GROUP)

    window = MainWindow()
    for candidate in arguments[1:]:
        path = Path(candidate)
        if path.is_file():
            window.set_initial_file(path)
            break
    window.show()
    return application.exec()
