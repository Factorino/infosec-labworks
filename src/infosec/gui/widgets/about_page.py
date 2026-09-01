from typing import TYPE_CHECKING, Final

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QGridLayout,
    QGroupBox,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)


if TYPE_CHECKING:
    from PySide6.QtGui import QFont


APP_NAME: Final[str] = "infosec"
APP_TITLE: Final[str] = "infosec — хэширование по ГОСТ Р 34.11-2012"
APP_SUBTITLE: Final[str] = "Изучение криптографических алгоритмов. Алгоритмы хэширования"

AUTHOR: Final[str] = "Масенькин Максим Сергеевич"
GROUP: Final[str] = "ПИбд-41"

LAB: Final[str] = "ИБ №2 — изучение криптографических алгоритмов, алгоритмы хэширования"
VARIANT_NUMBER: Final[int] = 20
VARIANT_TASK: Final[str] = "Вариант 4 — хэш-функция ГОСТ Р 34.11"

ALGORITHM: Final[str] = "ГОСТ Р 34.11-2012 «Стрибог»"
STANDARD: Final[str] = (
    "ГОСТ Р 34.11-2012 «Информационная технология. Криптографическая защита "
    "информации. Функция хэширования», введён в действие с 01.01.2013 взамен "
    "ГОСТ Р 34.11-94; англоязычное изложение — RFC 6986"
)
DIGEST_NOTE: Final[str] = (
    "Длина хэш-кода 256 и 512 бит; размер блока и внутреннего состояния — 512 бит"
)
FILE_NOTE: Final[str] = (
    "Файл любого формата читается по частям и не поднимается в память целиком, "
    "поэтому размер обрабатываемого файла ничем не ограничен"
)
VERIFICATION_NOTE: Final[str] = (
    "Реализация сверена с контрольными примерами раздела 10 стандарта "
    "и с посторонними инструментами (openssl gost-engine, gostcrypto)"
)


def _value(text: str) -> QLabel:
    label = QLabel(text)
    label.setWordWrap(True)
    label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    policy: QSizePolicy = label.sizePolicy()
    policy.setHeightForWidth(True)
    label.setSizePolicy(policy)
    return label


def _group(title: str, rows: tuple[tuple[str, str], ...]) -> QGroupBox:
    group = QGroupBox(title)
    grid = QGridLayout(group)
    grid.setColumnStretch(1, 1)
    grid.setHorizontalSpacing(12)
    for index, (name, text) in enumerate(rows):
        key = QLabel(name)
        key.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        grid.addWidget(key, index, 0)
        grid.addWidget(_value(text), index, 1)
    return group


class AboutPage(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        title = QLabel(APP_TITLE)
        title_font: QFont = title.font()
        title_font.setPointSize(title_font.pointSize() + 4)
        title_font.setBold(True)
        title.setFont(title_font)

        subtitle = QLabel(APP_SUBTITLE)
        subtitle.setWordWrap(True)
        subtitle.setStyleSheet("color: palette(mid);")

        student = _group(
            "Студент",
            (("Автор:", AUTHOR), ("Группа:", GROUP)),
        )
        work = _group(
            "Работа",
            (
                ("Лабораторная работа:", LAB),
                ("Вариант:", f"№{VARIANT_NUMBER}"),
                ("Задание варианта:", VARIANT_TASK),
            ),
        )
        algorithm = _group(
            "Алгоритм",
            (
                ("Реализовано:", ALGORITHM),
                ("Стандарт:", STANDARD),
                ("Параметры:", DIGEST_NOTE),
                ("Обработка файла:", FILE_NOTE),
                ("Проверка:", VERIFICATION_NOTE),
            ),
        )

        layout = QVBoxLayout(self)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(8)
        layout.addWidget(student)
        layout.addWidget(work)
        layout.addWidget(algorithm)
        layout.addStretch(1)
