from pathlib import Path
from typing import Final, override

from PySide6.QtCore import QMimeData, Qt
from PySide6.QtGui import QAction, QCloseEvent, QDragEnterEvent, QDropEvent, QKeySequence
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFrame,
    QMainWindow,
    QMenu,
    QPushButton,
    QScrollArea,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from infosec.gui.widgets.about_page import APP_TITLE, VARIANT_NUMBER, AboutPage
from infosec.gui.widgets.hash_page import HashPage
from infosec.gui.widgets.help_page import HelpPage
from infosec.gui.widgets.trace_dialog import TraceDialog
from infosec.gui.widgets.vectors_page import VectorsPage


_HASH_TAB: Final[int] = 0


class MainWindow(QMainWindow):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"{APP_TITLE} — вариант №{VARIANT_NUMBER}")
        self.resize(720, 480)
        self.setAcceptDrops(True)

        self._hash_page: HashPage = HashPage()
        self._vectors_page: VectorsPage = VectorsPage()

        self._tabs: QTabWidget = QTabWidget()
        self._tabs.addTab(self._hash_page, "Хэширование")
        self._tabs.addTab(self._vectors_page, "Контрольные примеры")
        self.setCentralWidget(self._tabs)

        self._vectors_page.trace_requested.connect(self._open_trace)
        for page in (self._hash_page, self._vectors_page):
            page.status_message.connect(self._show_status)

        self._build_menu()
        self._show_status("Выберите файл или введите строку")

    def _build_menu(self) -> None:
        file_menu: QMenu = self.menuBar().addMenu("&Файл")
        for title, shortcut, slot in (
            ("Открыть файл…", QKeySequence.StandardKey.Open, self._open_file),
            ("Вычислить хэш", QKeySequence("Ctrl+R"), self._run_hashing),
        ):
            action = QAction(title, self)
            action.setShortcut(shortcut)
            action.triggered.connect(slot)
            file_menu.addAction(action)
        file_menu.addSeparator()
        quit_action = QAction("Выход", self)
        quit_action.setShortcut(QKeySequence.StandardKey.Quit)
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)

        help_menu: QMenu = self.menuBar().addMenu("&Справка")
        algorithm = QAction("Описание алгоритма", self)
        algorithm.setShortcut(QKeySequence.StandardKey.HelpContents)
        algorithm.triggered.connect(self._show_help)
        help_menu.addAction(algorithm)
        about = QAction("О программе", self)
        about.triggered.connect(self._show_about)
        help_menu.addAction(about)

    def set_initial_file(self, path: Path) -> None:
        self._hash_page.set_file(path)

    def _open_file(self) -> None:
        self._tabs.setCurrentIndex(_HASH_TAB)
        self._hash_page.choose_file()

    def _run_hashing(self) -> None:
        self._tabs.setCurrentIndex(_HASH_TAB)
        self._hash_page.start()

    def _open_trace(self, vector_index: int, digest_size: int) -> None:
        TraceDialog(self, vector_index, digest_size).exec()

    def _show_help(self) -> None:
        self._show_page("Описание алгоритма", HelpPage(), 720, 620)

    def _show_about(self) -> None:
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setFrameShape(QFrame.Shape.NoFrame)
        area.setWidget(AboutPage())
        self._show_page("О программе", area, 660, 560)

    def _show_page(self, title: str, page: QWidget, width: int, height: int) -> None:
        dialog = QDialog(self)
        dialog.setWindowTitle(title)
        dialog.resize(width, height)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(dialog.reject)
        close: QPushButton | None = buttons.button(QDialogButtonBox.StandardButton.Close)
        if close is not None:
            close.setText("Закрыть")

        layout = QVBoxLayout(dialog)
        layout.addWidget(page, 1)
        layout.addWidget(buttons)
        dialog.exec()

    def _show_status(self, message: str) -> None:
        self.statusBar().showMessage(message)

    @override
    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        if event.mimeData().hasUrls():
            event.setDropAction(Qt.DropAction.CopyAction)
            event.acceptProposedAction()

    @override
    def dropEvent(self, event: QDropEvent) -> None:
        mime: QMimeData = event.mimeData()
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
