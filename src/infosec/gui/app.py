"""Сборка и запуск приложения Qt."""

from pathlib import Path
import sys

from PySide6.QtWidgets import QApplication

from infosec.gui.main_window import MainWindow
from infosec.main.config.about import ABOUT


def run(argv: list[str] | None = None) -> int:
    """Поднимает окно; первый позиционный аргумент трактуется как файл."""
    arguments = sys.argv if argv is None else argv
    application = QApplication(arguments)
    application.setApplicationName(ABOUT.app_name)
    application.setApplicationDisplayName(ABOUT.app_name)
    application.setApplicationVersion(ABOUT.version)
    application.setOrganizationName(ABOUT.group)

    window = MainWindow()
    for candidate in arguments[1:]:
        path = Path(candidate)
        if path.is_file():
            window.set_initial_file(path)
            break
    window.show()
    return application.exec()
