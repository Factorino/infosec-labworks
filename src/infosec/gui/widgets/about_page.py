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
APP_TITLE: Final[str] = "infosec — шифрование по ГОСТ Р 34.12-2018"
APP_SUBTITLE: Final[str] = "Изучение криптографических алгоритмов. Алгоритмы шифрования"

AUTHOR: Final[str] = "Масенькин Максим Сергеевич"
GROUP: Final[str] = "ПИбд-41"

LAB: Final[str] = "ИБ №3 — изучение криптографических алгоритмов, алгоритмы шифрования"
VARIANT_NUMBER: Final[int] = 20
VARIANT_TASK: Final[str] = (
    "Вариант 6 — ГОСТ Р 34.12-2018 «Магма» (ГОСТ 28147), режим гаммирования с ОС"
)

ALGORITHM: Final[str] = "ГОСТ Р 34.12-2018 «Магма», гаммирование с обратной связью"
STANDARD: Final[str] = (
    "ГОСТ Р 34.12-2018 «Информационная технология. Криптографическая защита "
    "информации. Блочные шифры», действует с 01.06.2019 взамен ГОСТ Р 34.12-2015; "
    "режимы работы — ГОСТ Р 34.13-2015, предшественник шифра — ГОСТ 28147-89"
)
PARAMETERS_NOTE: Final[str] = (
    "Длина блока 64 бита, длина ключа 256 бит, 32 раунда; синхропосылка 64 бита"
)
KEY_NOTE: Final[str] = (
    "Пароль вводится с клавиатуры или читается из файла; ключ вырабатывается "
    "функцией PBKDF2 на HMAC-Стрибог-512 (Р 50.1.111-2016) с солью из заголовка"
)
FILE_NOTE: Final[str] = (
    "Файл любого формата обрабатывается по частям и не поднимается в память "
    "целиком; целостность и правильность пароля подтверждает имитовставка "
    "по ГОСТ Р 34.13-2015"
)
VERIFICATION_NOTE: Final[str] = (
    "Реализация сверена с контрольными примерами приложений ГОСТ Р 34.12-2015, "
    "ГОСТ Р 34.13-2015, Р 50.1.111-2016 и Р 50.1.113-2016"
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
                ("Параметры:", PARAMETERS_NOTE),
                ("Ключ:", KEY_NOTE),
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
