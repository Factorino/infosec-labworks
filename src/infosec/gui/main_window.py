"""Главное окно: вкладки, меню и строка состояния."""

from pathlib import Path
from typing import override

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QCloseEvent, QDragEnterEvent, QDropEvent, QKeySequence
from PySide6.QtWidgets import QMainWindow, QTabWidget, QWidget

from infosec.gui.widgets.about_page import AboutPage
from infosec.gui.widgets.hash_page import HashPage
from infosec.gui.widgets.help_page import HelpPage
from infosec.gui.widgets.trace_page import TracePage
from infosec.gui.widgets.verify_page import VerifyPage
from infosec.main.config.about import ABOUT


_HASH_TAB = 0
_VERIFY_TAB = 1
_TRACE_TAB = 2
_HELP_TAB = 3
_ABOUT_TAB = 4


class MainWindow(QMainWindow):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"{ABOUT.full_name} — вариант №{ABOUT.variant_number}")
        self.resize(920, 760)
        self.setAcceptDrops(True)

        self._hash_page = HashPage()
        self._verify_page = VerifyPage()
        self._trace_page = TracePage()

        self._tabs = QTabWidget()
        self._tabs.addTab(self._hash_page, "Хэширование")
        self._tabs.addTab(self._verify_page, "Сверка")
        self._tabs.addTab(self._trace_page, "Один цикл")
        self._tabs.addTab(HelpPage(), "Справка")
        self._tabs.addTab(AboutPage(), "О программе")
        self.setCentralWidget(self._tabs)

        self._hash_page.file_changed.connect(self._trace_page.set_file)
        for page in (self._hash_page, self._verify_page, self._trace_page):
            page.status_message.connect(self._show_status)

        self._build_menu()
        self._show_status("Выберите файл или откройте вкладку «Сверка»")

    def _build_menu(self) -> None:
        file_menu = self.menuBar().addMenu("&Файл")

        open_action = QAction("Открыть файл…", self)
        open_action.setShortcut(QKeySequence.StandardKey.Open)
        open_action.triggered.connect(self._open_file)
        file_menu.addAction(open_action)

        run_action = QAction("Вычислить хэш", self)
        run_action.setShortcut(QKeySequence("Ctrl+R"))
        run_action.triggered.connect(self._run_hashing)
        file_menu.addAction(run_action)

        file_menu.addSeparator()
        quit_action = QAction("Выход", self)
        quit_action.setShortcut(QKeySequence.StandardKey.Quit)
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)

        help_menu = self.menuBar().addMenu("&Справка")
        for title, shortcut, tab in (
            ("Описание алгоритма", QKeySequence.StandardKey.HelpContents, _HELP_TAB),
            ("Контрольные примеры", None, _VERIFY_TAB),
            ("Разбор одного цикла", None, _TRACE_TAB),
            ("О программе", None, _ABOUT_TAB),
        ):
            action = QAction(title, self)
            if shortcut is not None:
                action.setShortcut(shortcut)
            action.triggered.connect(
                lambda _checked=False, index=tab: self._tabs.setCurrentIndex(index)
            )
            help_menu.addAction(action)

    def set_initial_file(self, path: Path) -> None:
        """Подставляет файл, переданный в командной строке."""
        self._hash_page.set_file(path)

    def _open_file(self) -> None:
        self._tabs.setCurrentIndex(_HASH_TAB)
        self._hash_page.choose_file()

    def _run_hashing(self) -> None:
        self._tabs.setCurrentIndex(_HASH_TAB)
        self._hash_page.start()

    def _show_status(self, message: str) -> None:
        self.statusBar().showMessage(message)

    @override
    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        if event.mimeData().hasUrls():
            event.setDropAction(Qt.DropAction.CopyAction)
            event.acceptProposedAction()

    @override
    def dropEvent(self, event: QDropEvent) -> None:
        mime = event.mimeData()
        if not mime.hasUrls():
            return
        path = Path(mime.urls()[0].toLocalFile())
        if path.is_file():
            self._tabs.setCurrentIndex(_HASH_TAB)
            self._hash_page.set_file(path)
            event.acceptProposedAction()

    @override
    def closeEvent(self, event: QCloseEvent) -> None:
        self._hash_page.wait_for_worker()
        super().closeEvent(event)
