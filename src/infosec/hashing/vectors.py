"""Контрольные примеры и самопроверка реализации.

Эталонные значения хранятся в записи стандарта (как они напечатаны в
разделе 10 RFC 6986). Общедоступные инструменты — openssl с gost-engine,
онлайн-калькуляторы, библиотеки pygost и gostcrypto — печатают то же самое
число с другого конца, поэтому у каждого примера есть обе формы записи.
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Final

from infosec.hashing.digest import DIGEST_SIZES, Streebog


@dataclass(frozen=True, slots=True)
class TestVector:
    name: str
    description: str
    message: bytes
    source: str
    #: Длина хэша в байтах -> эталонный хэш в записи стандарта.
    expected: Mapping[int, str]

    def standard_hex(self, digest_size: int) -> str:
        return self.expected[digest_size]

    def tool_hex(self, digest_size: int) -> str:
        """Тот же эталон в порядке байтов, который выдают сторонние программы."""
        return bytes.fromhex(self.expected[digest_size])[::-1].hex()


#: Сообщение M1 из раздела 10.1 RFC 6986 — 63 байта ASCII-цифр.
_M1: Final[bytes] = b"012345678901234567890123456789012345678901234567890123456789012"

#: Сообщение M2 из раздела 10.2 — 72 байта текста в кодировке CP1251.
#: «Се ветри, Стрибожи внуци, веютъ с моря стрелами на храбрыя плъкы Игоревы».
_M2: Final[bytes] = bytes.fromhex(
    "fbe2e5f0eee3c820fbeafaebef20fffbf0e1e0f0f520e0ed20e8ece0ebe5f0f2"
    "f120fff0eeec20f120faf2fee5e2202ce8f6f3ede220e8e6eee1e8f0f2d1202c"
    "e8f0f2e5e220e5d1",
)[::-1]

RFC_SOURCE: Final[str] = "ГОСТ Р 34.11-2012, раздел 10 (он же RFC 6986)"
TOOL_SOURCE: Final[str] = "openssl gost-engine, gostcrypto, онлайн-калькуляторы"

TEST_VECTORS: Final[tuple[TestVector, ...]] = (
    TestVector(
        name="M1",
        description="63 байта ASCII: «012345678901234567890123456789...012»",
        message=_M1,
        source=RFC_SOURCE,
        expected={
            32: "00557be5e584fd52a449b16b0251d05d27f94ab76cbaa6da890b59d8ef1e159d",
            64: (
                "486f64c1917879417fef082b3381a4e211c324f074654c38823a7b76f830ad00"
                "fa1fbae42b1285c0352f227524bc9ab16254288dd6863dccd5b9f54a1ad0541b"
            ),
        },
    ),
    TestVector(
        name="M2",
        description="72 байта текста в CP1251: «Се ветри, Стрибожи внуци...»",
        message=_M2,
        source=RFC_SOURCE,
        expected={
            32: "508f7e553c06501d749a66fc28c6cac0b005746d97537fa85d9e40904efed29d",
            64: (
                "28fbc9bada033b1460642bdcddb90c3fb3e56c497ccd0f62b8a2ad4935e85f03"
                "7613966de4ee00531ae60f3b5a47f8dae06915d5f2f194996fcabf2622e6881e"
            ),
        },
    ),
    TestVector(
        name="Пустое сообщение",
        description="0 байт — проверяет дополнение блока на шаге 3",
        message=b"",
        source=TOOL_SOURCE,
        expected={
            32: "bbe19c8d2025d99f943a932a0b365a822aa36a4c479d22cc02c8973e219a533f",
            64: (
                "8a1a1c4cbf909f8ecb81cd1b5c713abad26a4cac2a5fda3ce86e352855712f36"
                "a7f0be98eb6cf51553b507b73a87e97946aebc29859255049f86aa09a25d948e"
            ),
        },
    ),
)


@dataclass(frozen=True, slots=True)
class CheckResult:
    vector: TestVector
    digest_size: int
    expected: str
    actual: str

    @property
    def passed(self) -> bool:
        return self.expected == self.actual


def run_self_check(
    vectors: Iterable[TestVector] = TEST_VECTORS,
    digest_sizes: Iterable[int] = DIGEST_SIZES,
) -> tuple[CheckResult, ...]:
    """Считает хэши контрольных примеров и сравнивает с эталонами."""
    sizes = tuple(digest_sizes)
    return tuple(
        CheckResult(
            vector=vector,
            digest_size=size,
            expected=vector.tool_hex(size),
            actual=Streebog(vector.message, digest_size=size).hexdigest(),
        )
        for vector in vectors
        for size in sizes
    )
