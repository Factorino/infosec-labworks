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
from infosec.hashing.constants import BLOCK_SIZE
from infosec.hashing.trace import RoundTrace, trace_first_block
from infosec.hashing.vectors import TEST_VECTORS


class TraceDialog(QDialog):
    def __init__(self, parent: QWidget | None, vector_index: int, digest_size: int) -> None:
        super().__init__(parent)
        vector = TEST_VECTORS[vector_index]
        self.setWindowTitle(f"Разбор одного цикла — {vector.name}, {digest_size * 8} бит")
        self.resize(760, 620)

        trace: RoundTrace = trace_first_block(
            vector.message[:BLOCK_SIZE],
            digest_size=digest_size,
            source=f"контрольный пример {vector.name}",
        )
        self._text: str = format_trace(trace)

        hint = hint_label(
            "Разбирается первый цикл сжатия: ключ K = LPS(h ⊕ N), полная итерация 1 "
            "шифрования E(K, m), состояния после итераций 2–12 и результат g_N. "
            "Раскладка повторяет пример раздела 10 стандарта.",
        )

        output = QPlainTextEdit()
        output.setReadOnly(True)
        output.setFont(monospace_font(-1))
        output.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        output.setPlainText(self._text)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        close: QPushButton | None = buttons.button(QDialogButtonBox.StandardButton.Close)
        if close is not None:
            close.setText("Закрыть")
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
            "streebog-round.txt",
            "Текстовые файлы (*.txt);;Все файлы (*)",
        )
        if not name:
            return
        try:
            Path(name).write_text(self._text, encoding="utf-8")
        except OSError as error:
            QMessageBox.critical(self, "Ошибка", f"Не удалось записать файл: {error.strerror}")
