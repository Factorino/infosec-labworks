"""Данные студента и работы, которые показывает интерфейс."""

from dataclasses import dataclass
from typing import Final


@dataclass(frozen=True, slots=True)
class AboutInfo:
    app_name: str
    full_name: str
    subtitle: str
    version: str
    author: str
    group: str
    lab: str
    variant_number: int
    variant_task: str
    algorithm: str
    standard: str
    digest_note: str
    file_note: str
    verification_note: str


ABOUT: Final[AboutInfo] = AboutInfo(
    app_name="infosec-hash",
    full_name="infosec-hash — хэширование по ГОСТ Р 34.11-2012",
    subtitle="Изучение криптографических алгоритмов. Алгоритмы хэширования",
    version="0.2.0",
    author="Масенькин Максим Сергеевич",
    group="ПИбд-41",
    lab="ИБ №2 — изучение криптографических алгоритмов, алгоритмы хэширования",
    variant_number=20,
    variant_task="Вариант 4 — хэш-функция ГОСТ Р 34.11",
    algorithm="ГОСТ Р 34.11-2012 «Стрибог»",
    standard=(
        "ГОСТ Р 34.11-2012 «Информационная технология. Криптографическая защита "
        "информации. Функция хэширования», введён в действие с 01.01.2013 взамен "
        "ГОСТ Р 34.11-94; англоязычное изложение — RFC 6986"
    ),
    digest_note="Длина хэш-кода 256 и 512 бит; размер блока и внутреннего состояния — 512 бит",
    file_note=(
        "Файл любого формата читается по частям и не поднимается в память целиком, "
        "поэтому размер обрабатываемого файла ничем не ограничен"
    ),
    verification_note=(
        "Реализация сверена с контрольными примерами раздела 10 стандарта "
        "и с посторонними инструментами (openssl gost-engine, gostcrypto)"
    ),
)
