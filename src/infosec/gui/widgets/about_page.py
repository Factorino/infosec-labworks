"""Вкладка «О программе»: данные студента и вариант задания."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFormLayout,
    QGroupBox,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from infosec.main.config.about import ABOUT


def _value(text: str) -> QLabel:
    label = QLabel(text)
    label.setWordWrap(True)
    label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    return label


class AboutPage(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        title = QLabel(ABOUT.full_name)
        title_font = title.font()
        title_font.setPointSize(title_font.pointSize() + 4)
        title_font.setBold(True)
        title.setFont(title_font)

        subtitle = QLabel(ABOUT.subtitle)
        subtitle.setWordWrap(True)
        subtitle.setStyleSheet("color: palette(mid);")

        student = QGroupBox("Студент")
        student_form = QFormLayout(student)
        student_form.addRow("Автор:", _value(ABOUT.author))
        student_form.addRow("Группа:", _value(ABOUT.group))

        work = QGroupBox("Работа")
        work_form = QFormLayout(work)
        work_form.addRow("Лабораторная работа:", _value(ABOUT.lab))
        work_form.addRow("Вариант:", _value(f"№{ABOUT.variant_number}"))
        work_form.addRow("Задание варианта:", _value(ABOUT.variant_task))

        algorithm = QGroupBox("Алгоритм")
        algorithm_form = QFormLayout(algorithm)
        algorithm_form.addRow("Реализовано:", _value(ABOUT.algorithm))
        algorithm_form.addRow("Стандарт:", _value(ABOUT.standard))
        algorithm_form.addRow("Параметры:", _value(ABOUT.digest_note))
        algorithm_form.addRow("Обработка файла:", _value(ABOUT.file_note))
        algorithm_form.addRow("Проверка:", _value(ABOUT.verification_note))
        algorithm_form.addRow("Версия программы:", _value(ABOUT.version))

        layout = QVBoxLayout(self)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(8)
        layout.addWidget(student)
        layout.addWidget(work)
        layout.addWidget(algorithm)
        layout.addStretch(1)
