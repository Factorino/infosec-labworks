from pathlib import Path
from typing import ClassVar, Final

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QButtonGroup,
    QFileDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QRadioButton,
    QVBoxLayout,
    QWidget,
)

from infosec.container import (
    CONTAINER_SUFFIX,
    ContainerError,
    Result,
    read_header,
)
from infosec.gui.formatting import format_duration, format_size, format_speed
from infosec.gui.widgets.password_input import PasswordInput
from infosec.gui.widgets.value_view import ValueView
from infosec.gui.workers import CryptWorker


_ANY_FILE_FILTER: Final[str] = (
    "Все файлы (*);;"
    "Документы (*.doc *.docx *.odt *.rtf *.pdf);;"
    "Таблицы (*.xls *.xlsx *.ods *.csv);;"
    "Изображения (*.png *.jpg *.jpeg *.bmp *.gif)"
)

_CONTAINER_FILTER: Final[str] = f"Зашифрованные файлы (*{CONTAINER_SUFFIX});;Все файлы (*)"

_MINIMUM_SIZE: Final[int] = 1024


class CryptPage(QWidget):
    status_message: ClassVar[Signal] = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._source: Path | None = None
        self._worker: CryptWorker | None = None
        self._total: int = 1

        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.addLayout(self._build_action_row())
        layout.addLayout(self._build_file_rows())
        layout.addWidget(self._build_password())
        layout.addWidget(self._build_info())
        layout.addLayout(self._build_run_row())
        layout.addWidget(self._build_progress())
        layout.addLayout(self._build_results())
        layout.addStretch(1)
        self._reset_results()

    def _build_action_row(self) -> QHBoxLayout:
        self._encrypt_mode: QRadioButton = QRadioButton("Зашифровать")
        self._encrypt_mode.setChecked(True)
        self._encrypt_mode.toggled.connect(self._on_action_changed)
        self._decrypt_mode: QRadioButton = QRadioButton("Расшифровать")
        self._action_group: QButtonGroup = QButtonGroup(self)
        self._action_group.addButton(self._encrypt_mode)
        self._action_group.addButton(self._decrypt_mode)

        row = QHBoxLayout()
        row.addWidget(QLabel("Действие:"))
        row.addWidget(self._encrypt_mode)
        row.addWidget(self._decrypt_mode)
        row.addStretch(1)
        return row

    def _build_file_rows(self) -> QGridLayout:
        self._source_field: QLineEdit = QLineEdit()
        self._source_field.setReadOnly(True)
        self._source_field.setPlaceholderText("файл не выбран — «Обзор…» или перетащите в окно")
        source_button = QPushButton("Обзор…")
        source_button.clicked.connect(self.choose_source)

        self._target_field: QLineEdit = QLineEdit()
        self._target_field.setPlaceholderText("имя подставляется автоматически")
        self._target_field.textChanged.connect(self._sync_actions)
        target_button = QPushButton("Обзор…")
        target_button.clicked.connect(self._choose_target)

        grid = QGridLayout()
        grid.setColumnStretch(1, 1)
        grid.addWidget(QLabel("Исходный файл:"), 0, 0)
        grid.addWidget(self._source_field, 0, 1)
        grid.addWidget(source_button, 0, 2)
        grid.addWidget(QLabel("Файл назначения:"), 1, 0)
        grid.addWidget(self._target_field, 1, 1)
        grid.addWidget(target_button, 1, 2)
        return grid

    def _build_password(self) -> PasswordInput:
        self._password: PasswordInput = PasswordInput()
        self._password.changed.connect(self._sync_actions)
        return self._password

    def _build_info(self) -> QLabel:
        self._info: QLabel = QLabel()
        return self._info

    def _build_run_row(self) -> QHBoxLayout:
        self._run_button: QPushButton = QPushButton("Выполнить")
        self._run_button.setDefault(True)
        self._run_button.clicked.connect(self.start)
        self._cancel_button: QPushButton = QPushButton("Отмена")
        self._cancel_button.clicked.connect(self._cancel)

        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(self._run_button)
        row.addWidget(self._cancel_button)
        return row

    def _build_progress(self) -> QProgressBar:
        self._progress: QProgressBar = QProgressBar()
        self._progress.setRange(0, 100)
        self._progress.setVisible(False)
        return self._progress

    def _build_results(self) -> QHBoxLayout:
        self._sync_view: ValueView = ValueView("Синхропосылка", "Синхропосылка")
        self._mac_view: ValueView = ValueView("Имитовставка", "Имитовставка")
        row = QHBoxLayout()
        for view in (self._sync_view, self._mac_view):
            view.copied.connect(self.status_message)
            row.addWidget(view)
        return row

    @property
    def source(self) -> Path | None:
        return self._source

    def set_source(self, path: Path) -> None:
        self._source = path
        self._source_field.setText(str(path))
        self._source_field.setCursorPosition(0)
        if path.suffix == CONTAINER_SUFFIX:
            self._decrypt_mode.setChecked(True)
        self._suggest_target()
        self._reset_results()

    def choose_source(self) -> None:
        start: str = str(self._source.parent) if self._source else ""
        decrypting: bool = not self._encrypt_mode.isChecked()
        name, _ = QFileDialog.getOpenFileName(
            self,
            "Файл для расшифрования" if decrypting else "Файл для шифрования",
            start,
            _CONTAINER_FILTER if decrypting else _ANY_FILE_FILTER,
        )
        if name:
            self.set_source(Path(name))

    def _choose_target(self) -> None:
        decrypting: bool = not self._encrypt_mode.isChecked()
        name, _ = QFileDialog.getSaveFileName(
            self,
            "Файл назначения",
            self._target_field.text(),
            _ANY_FILE_FILTER if decrypting else _CONTAINER_FILTER,
        )
        if name:
            self._target_field.setText(name)
            self._target_field.setCursorPosition(0)

    def _suggest_target(self) -> None:
        if self._source is None:
            return
        if self._encrypt_mode.isChecked():
            suggested: Path = self._source.with_name(self._source.name + CONTAINER_SUFFIX)
        else:
            suggested = self._source.with_name(self._original_name())
        self._target_field.setText(str(suggested))
        self._target_field.setCursorPosition(0)

    def _original_name(self) -> str:
        if self._source is None:
            return ""
        try:
            return read_header(self._source).original_name
        except (OSError, ContainerError):
            return self._source.stem or f"{self._source.name}.открытый"

    def _on_action_changed(self) -> None:
        self._suggest_target()
        self._reset_results()

    def _reset_results(self) -> None:
        for view in (self._sync_view, self._mac_view):
            view.set_value(None)
            view.setVisible(False)
        self._progress.setValue(0)
        self._progress.setVisible(False)
        self._update_info()
        self._sync_actions()

    def _update_info(self) -> None:
        if self._source is None:
            self._info.setText("Файл не выбран")
            return
        try:
            size: int = self._source.stat().st_size
        except OSError as error:
            self._info.setText(f"не удалось прочитать сведения о файле: {error.strerror}")
            return
        small: bool = size < _MINIMUM_SIZE and self._encrypt_mode.isChecked()
        note: str = "  ⚠ меньше 1 кБ" if small else ""
        self._info.setText(f"{self._source.name} — {format_size(size)}{note}")

    def _sync_actions(self) -> None:
        running: bool = self._worker is not None
        ready: bool = (
            self._source is not None
            and bool(self._target_field.text())
            and self._password.is_ready()
        )
        self._run_button.setEnabled(ready and not running)
        self._cancel_button.setEnabled(running)
        self._cancel_button.setVisible(running)

    def start(self) -> None:
        if self._worker is not None or self._source is None:
            return
        if not self._source.is_file():
            QMessageBox.warning(self, "Файл недоступен", f"Файл {self._source} не найден.")
            return
        target = Path(self._target_field.text())
        if target == self._source:
            QMessageBox.warning(
                self,
                "Совпадают имена",
                "Файл назначения должен отличаться от исходного.",
            )
            return
        try:
            password: bytes = self._password.password()
        except OSError as error:
            QMessageBox.critical(
                self,
                "Не удалось прочитать пароль",
                f"Файл с паролем не читается: {error.strerror}",
            )
            return
        if not password:
            QMessageBox.warning(self, "Пустой пароль", "Пароль не задан.")
            return

        self._reset_results()
        decrypting: bool = not self._encrypt_mode.isChecked()
        self._total = max(1, self._source.stat().st_size * (2 if decrypting else 1))
        worker = CryptWorker(self._source, target, password, decrypting=decrypting)
        worker.progressed.connect(self._on_progress)
        worker.completed.connect(self._on_completed)
        worker.failed.connect(self._on_failed)
        worker.cancelled.connect(self._on_cancelled)
        worker.finished.connect(self._on_worker_finished)
        self._worker = worker
        self._progress.setVisible(True)
        self.status_message.emit(
            f"{'Расшифрование' if decrypting else 'Шифрование'} {self._source.name}…",
        )
        self._sync_actions()
        worker.start()

    def _cancel(self) -> None:
        if self._worker is not None:
            self._worker.cancel()

    def _on_progress(self, processed: int) -> None:
        self._progress.setValue(min(100, processed * 100 // self._total))

    def _on_completed(self, result: Result, elapsed: float) -> None:
        self._sync_view.set_value(result.sync)
        self._mac_view.set_value(result.mac)
        for view in (self._sync_view, self._mac_view):
            view.setVisible(True)
        self._progress.setVisible(False)
        action: str = "Расшифровано" if not self._encrypt_mode.isChecked() else "Зашифровано"
        self.status_message.emit(
            f"{action}: {format_size(result.target_size)} за {format_duration(elapsed)} "
            f"({format_speed(result.source_size, elapsed)})",
        )

    def _on_failed(self, message: str) -> None:
        self._progress.setVisible(False)
        self.status_message.emit("Обработка не выполнена")
        QMessageBox.critical(self, "Ошибка", message[:1].upper() + message[1:])

    def _on_cancelled(self) -> None:
        self._progress.setVisible(False)
        self.status_message.emit("Обработка прервана")

    def _on_worker_finished(self) -> None:
        if self._worker is not None:
            self._worker.deleteLater()
        self._worker = None
        self._sync_actions()

    def wait_for_worker(self) -> None:
        if self._worker is not None:
            self._worker.cancel()
            self._worker.wait()
