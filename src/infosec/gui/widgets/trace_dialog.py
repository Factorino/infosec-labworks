from pathlib import Path

from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from infosec.gui.formatting import format_trace
from infosec.gui.style import hint_label, monospace_font
from infosec.magma.constants import BLOCK_SIZE
from infosec.magma.trace import trace_cycle
from infosec.magma.vectors import DEMO_KEY, DEMO_PLAINTEXT, DEMO_SYNC


class TraceDialog(QDialog):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Разбор одного цикла")
        self.resize(760, 620)

        self._text: str = format_trace(
            trace_cycle(
                DEMO_KEY,
                DEMO_SYNC,
                DEMO_PLAINTEXT[:BLOCK_SIZE],
                "контрольный пример приложения А ГОСТ Р 34.13-2015",
            ),
        )

        hint = hint_label(
            "Разбирается один цикл гаммирования с обратной связью: выработка гаммы "
            "шифрованием регистра, наложение её на блок открытого текста и сдвиг "
            "регистра. Первый раунд расписан по шагам преобразования g, для "
            "остальных показано состояние после каждого раунда.",
        )

        output = QPlainTextEdit()
        output.setReadOnly(True)
        output.setFont(monospace_font(-1))
        output.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        output.setPlainText(self._text)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        buttons.button(QDialogButtonBox.StandardButton.Close).setText("Закрыть")
        save = QPushButton("Сохранить разбор…")
        save.clicked.connect(self._save)
        buttons.addButton(save, QDialogButtonBox.ButtonRole.ActionRole)

        layout = QVBoxLayout(self)
        layout.addWidget(hint)
        layout.addWidget(output, 1)
        layout.addWidget(buttons)

    def _save(self) -> None:
        name, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить разбор",
            "magma-cycle.txt",
            "Текстовые файлы (*.txt);;Все файлы (*)",
        )
        if not name:
            return
        try:
            Path(name).write_text(self._text, encoding="utf-8")
        except OSError as error:
            QMessageBox.critical(self, "Ошибка", f"Не удалось записать файл: {error.strerror}")
