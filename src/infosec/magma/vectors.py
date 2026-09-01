from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import Final

from infosec.magma.cfb import decrypt, encrypt
from infosec.magma.cipher import Magma
from infosec.magma.kdf import Hmac, pbkdf2
from infosec.magma.mac import mac


# Ключ из контрольных примеров обоих стандартов.
DEMO_KEY: Final[bytes] = bytes.fromhex(
    "ffeeddccbbaa99887766554433221100f0f1f2f3f4f5f6f7f8f9fafbfcfdfeff",
)

# Открытый текст примера раздела А.2 ГОСТ Р 34.13-2015 — четыре блока.
DEMO_PLAINTEXT: Final[bytes] = bytes.fromhex(
    "92def06b3c130a59db54c704f8189d204a98fb2e67a8024c8912409b17b57e41",
)

# Синхропосылка примера гаммирования с обратной связью: регистр в два блока.
DEMO_SYNC_DOUBLE: Final[bytes] = bytes.fromhex("1234567890abcdef234567890abcdef1")

# Синхропосылка для регистра в один блок — режим ГОСТ 28147-89.
DEMO_SYNC: Final[bytes] = bytes.fromhex("1234567890abcdef")

_BLOCK_SOURCE: Final[str] = "ГОСТ Р 34.12-2015, приложение А.2"
_MODE_SOURCE: Final[str] = "ГОСТ Р 34.13-2015, приложение А.2"
_TOOL_SOURCE: Final[str] = "сверено с реализацией gostcrypto"
_PBKDF_SOURCE: Final[str] = "Р 50.1.111-2016, приложение А"
_HMAC_SOURCE: Final[str] = "Р 50.1.113-2016, приложение А"


@dataclass(frozen=True, slots=True)
class TestVector:
    name: str
    description: str
    source: str
    expected: str
    compute: Callable[[], str]


TEST_VECTORS: Final[tuple[TestVector, ...]] = (
    TestVector(
        name="Шифрование блока",
        description="e(fedcba9876543210) на ключе ffeeddcc…fcfdfeff",
        source=_BLOCK_SOURCE,
        expected="4ee901e5c2d8ca3d",
        compute=lambda: Magma(DEMO_KEY).encrypt_block(bytes.fromhex("fedcba9876543210")).hex(),
    ),
    TestVector(
        name="Расшифрование блока",
        description="d(4ee901e5c2d8ca3d) на том же ключе",
        source=_BLOCK_SOURCE,
        expected="fedcba9876543210",
        compute=lambda: Magma(DEMO_KEY).decrypt_block(bytes.fromhex("4ee901e5c2d8ca3d")).hex(),
    ),
    TestVector(
        name="Гаммирование с ОС, m = 2n",
        description="четыре блока при регистре в 128 бит",
        source=_MODE_SOURCE,
        expected=("db37e0e266903c830d46644c1f9a089c24bdd2035315d38bbcc0321421075505"),
        compute=lambda: encrypt(DEMO_KEY, DEMO_SYNC_DOUBLE, DEMO_PLAINTEXT).hex(),
    ),
    TestVector(
        name="Гаммирование с ОС, m = n",
        description="те же данные при регистре в 64 бита — режим ГОСТ 28147-89",
        source=_TOOL_SOURCE,
        expected=("db37e0e266903c83b571ee29cca54ce791fabcb3abbe2fe3ff5d972d770f6ae9"),
        compute=lambda: encrypt(DEMO_KEY, DEMO_SYNC, DEMO_PLAINTEXT).hex(),
    ),
    TestVector(
        name="Расшифрование гаммированием",
        description="обратный ход того же примера возвращает открытый текст",
        source=_TOOL_SOURCE,
        expected=DEMO_PLAINTEXT.hex(),
        compute=lambda: decrypt(
            DEMO_KEY,
            DEMO_SYNC,
            encrypt(DEMO_KEY, DEMO_SYNC, DEMO_PLAINTEXT),
        ).hex(),
    ),
    TestVector(
        name="Имитовставка",
        description="MAC четырёх блоков открытого текста, старшие 32 бита",
        source=_MODE_SOURCE,
        expected="154e7210",
        compute=lambda: mac(DEMO_KEY, DEMO_PLAINTEXT, 4).hex(),
    ),
    TestVector(
        name="HMAC на Стрибоге-512",
        description="ключ 000102…1f, сообщение 0126bdb8…0100",
        source=_HMAC_SOURCE,
        expected=(
            "a59bab22ecae19c65fbde6e5f4e9f5d8549d31f037f9df9b905500e171923a77"
            "3d5f1530f2ed7e964cb2eedc29e9ad2f3afe93b2814f79f5000ffc0366c251e6"
        ),
        compute=lambda: (
            Hmac(bytes(range(32))).compute(bytes.fromhex("0126bdb87800af214341456563780100")).hex()
        ),
    ),
    TestVector(
        name="Выработка ключа из пароля",
        description="PBKDF2 при пароле «password», соли «salt» и одной итерации",
        source=_PBKDF_SOURCE,
        expected=(
            "64770af7f748c3b1c9ac831dbcfd85c26111b30a8a657ddc3056b80ca73e040d"
            "2854fd36811f6d825cc4ab66ec0a68a490a9e5cf5156b3a2b7eecddbf9a16b47"
        ),
        compute=lambda: pbkdf2(b"password", b"salt", 1, 64).hex(),
    ),
)


@dataclass(frozen=True, slots=True)
class CheckResult:
    vector: TestVector
    actual: str

    @property
    def passed(self) -> bool:
        return self.vector.expected == self.actual


def run_self_check(vectors: Iterable[TestVector] = TEST_VECTORS) -> tuple[CheckResult, ...]:
    """Прогоняет контрольные примеры и сравнивает результаты с эталонами."""
    return tuple(CheckResult(vector=vector, actual=vector.compute()) for vector in vectors)
