from typing import Final

from infosec.magma.constants import (
    BLOCK_SIZE,
    KEY_SIZE,
    PI,
    ROTATION,
    ROUNDS,
    WORD_MASK,
    WORD_SIZE,
)


# Число бит в слове, по которому идут сложение и циклический сдвиг.
_WORD_BITS: Final[int] = WORD_SIZE * 8

# Число тетрад в 32-битном слове — столько подстановок в таблице Pi.
_NIBBLES: Final[int] = _WORD_BITS // 4


class InvalidKeySizeError(ValueError):
    def __init__(self, size: int) -> None:
        super().__init__(f"длина ключа {size} байт, требуется {KEY_SIZE}")


class InvalidBlockSizeError(ValueError):
    def __init__(self, size: int) -> None:
        super().__init__(f"длина блока {size} байт, требуется {BLOCK_SIZE}")


def add32(left: int, right: int) -> int:
    """Сложение в кольце вычетов по модулю 2^32 (операция [+] раздела 4)."""
    return (left + right) & WORD_MASK


def rotate(value: int) -> int:
    """Циклический сдвиг 32-битного слова влево на 11 разрядов."""
    return ((value << ROTATION) | (value >> (_WORD_BITS - ROTATION))) & WORD_MASK


def substitute(value: int) -> int:
    """Преобразование t: каждая тетрада заменяется по своей подстановке Pi_i.

    Слово разбивается на восемь тетрад, младшая обрабатывается подстановкой
    Pi_0, старшая — Pi_7. Запись буквально повторяет определение раздела
    5.1.1 и используется в разборе раунда; в шифровании работает быстрый
    вариант на таблицах.
    """
    result = 0
    for index in range(_NIBBLES):
        result |= PI[index][(value >> (4 * index)) & 0xF] << (4 * index)
    return result


def _build_tables() -> tuple[tuple[int, ...], ...]:
    """Готовит четыре таблицы по 256 значений — подстановка вместе со сдвигом.

    Байт слова накрывает ровно две соседние тетрады, поэтому подстановку
    можно выполнять сразу над байтом. Циклический сдвиг переставляет
    разряды и не смешивает их между собой, значит его можно применить
    к каждому слагаемому отдельно и внести в таблицу. Итог: преобразование
    t со сдвигом — четыре обращения к таблице вместо шестнадцати.
    """
    tables: list[tuple[int, ...]] = []
    for index in range(WORD_SIZE):
        low: tuple[int, ...] = PI[index * 2]
        high: tuple[int, ...] = PI[index * 2 + 1]
        shift: int = index * 8
        tables.append(
            tuple(
                rotate((low[value & 0xF] | high[value >> 4] << 4) << shift) for value in range(256)
            ),
        )
    return tuple(tables)


_TABLES: Final[tuple[tuple[int, ...], ...]] = _build_tables()


def g(round_key: int, half: int) -> int:
    """Преобразование g[k](a) = (t(a [+] k)) <<< 11 (раздел 5.1.1)."""
    value: int = (half + round_key) & WORD_MASK
    return (
        _TABLES[0][value & 0xFF]
        | _TABLES[1][value >> 8 & 0xFF]
        | _TABLES[2][value >> 16 & 0xFF]
        | _TABLES[3][value >> 24]
    )


def round_keys(key: bytes) -> tuple[int, ...]:
    """Разворачивает ключ в 32 итерационных ключа (раздел 5.1.2).

    Ключ K = k1 || ... || k8 делится на восемь 32-битных частей, старшая
    из которых — k1. Ключи идут в порядке k1..k8 три раза подряд, а на
    последних восьми раундах — в обратном порядке k8..k1.
    """
    if len(key) != KEY_SIZE:
        raise InvalidKeySizeError(len(key))
    parts: tuple[int, ...] = tuple(
        int.from_bytes(key[offset : offset + WORD_SIZE], "big")
        for offset in range(0, KEY_SIZE, WORD_SIZE)
    )
    return parts * 3 + parts[::-1]


class Magma:
    """Блочный шифр ГОСТ Р 34.12-2018 «Магма» (он же ГОСТ 28147-89).

    Блок 64 бита, ключ 256 бит, 32 раунда сети Фейстеля. Блок трактуется
    как двоичный вектор, записанный старшим байтом вперёд, и делится на
    старшую половину a1 и младшую a0.
    """

    block_size: Final[int] = BLOCK_SIZE
    key_size: Final[int] = KEY_SIZE

    def __init__(self, key: bytes) -> None:
        self._keys: tuple[int, ...] = round_keys(key)

    @property
    def keys(self) -> tuple[int, ...]:
        return self._keys

    def encrypt_block(self, block: bytes) -> bytes:
        return self._run(block, self._keys)

    def decrypt_block(self, block: bytes) -> bytes:
        """Расшифровывает блок теми же раундами, но с обратным порядком ключей."""
        return self._run(block, self._keys[::-1])

    def _run(self, block: bytes, keys: tuple[int, ...]) -> bytes:
        """Прогоняет блок через 32 раунда.

        Раунд G[k](a1, a0) = (a0, g[k](a0) (xor) a1) меняет половины местами.
        Последний раунд G*[k](a1, a0) = (g[k](a0) (xor) a1, a0) обходится
        без перестановки — именно поэтому расшифрование получается тем же
        преобразованием с обращённым порядком ключей.
        """
        if len(block) != BLOCK_SIZE:
            raise InvalidBlockSizeError(len(block))
        value: int = int.from_bytes(block, "big")
        left: int = value >> _WORD_BITS
        right: int = value & WORD_MASK
        for round_key in keys[: ROUNDS - 1]:
            left, right = right, left ^ g(round_key, right)
        left ^= g(keys[ROUNDS - 1], right)
        return ((left << _WORD_BITS) | right).to_bytes(BLOCK_SIZE, "big")
