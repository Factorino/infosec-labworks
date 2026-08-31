"""Элементарные преобразования над 512-битными векторами (раздел 7 стандарта).

Вектор V_512 представлен объектом ``bytes`` длиной 64 байта в том же порядке,
в каком он печатается в стандарте: байт с индексом 0 — старший (левый).
Именно поэтому байты сообщения, прочитанные из файла, разворачиваются
перед обработкой (см. :func:`block_to_vector`).
"""

from typing import Final

from infosec.hashing.constants import BLOCK_SIZE, PI, TAU, A


#: Модуль, по которому складываются счётчик N и контрольная сумма Sigma.
MODULUS_512: Final[int] = 1 << 512

#: Число 64-битных слов в векторе V_512.
WORDS: Final[int] = BLOCK_SIZE // 8


def block_to_vector(chunk: bytes) -> bytes:
    """Переводит порядок байтов потока в порядок вектора стандарта.

    Стандарт записывает сообщение справа налево (шаг 2.2: ``M = M' || m``),
    поэтому первый байт файла оказывается младшим байтом вектора.
    """
    return chunk[::-1]


def vector_to_int(vector: bytes) -> int:
    return int.from_bytes(vector, "big")


def int_to_vector(value: int) -> bytes:
    return (value % MODULUS_512).to_bytes(BLOCK_SIZE, "big")


def xor512(left: bytes, right: bytes) -> bytes:
    """X[k](a) = k (xor) a."""
    return (vector_to_int(left) ^ vector_to_int(right)).to_bytes(BLOCK_SIZE, "big")


def add512(left: bytes, right: bytes) -> bytes:
    """Сложение векторов как целых чисел по модулю 2^512."""
    return int_to_vector(vector_to_int(left) + vector_to_int(right))


def substitute(state: bytes) -> bytes:
    """S: подстановка Pi, применённая к каждому из 64 байтов независимо."""
    return state.translate(PI)


def permute(state: bytes) -> bytes:
    """P: перестановка байтов Tau, то есть транспонирование матрицы 8x8."""
    return bytes(state[TAU[index]] for index in range(BLOCK_SIZE))


def linear(state: bytes) -> bytes:
    """L: умножение каждого 64-битного слова на матрицу A над GF(2).

    Прямая, «учебная» запись определения из раздела 6.4: старшему биту слова
    соответствует строка A[0], младшему — A[63].
    """
    result = bytearray(BLOCK_SIZE)
    for word_index in range(WORDS):
        offset = word_index * 8
        word = int.from_bytes(state[offset : offset + 8], "big")
        accumulator = 0
        for bit in range(64):
            if word >> (63 - bit) & 1:
                accumulator ^= A[bit]
        result[offset : offset + 8] = accumulator.to_bytes(8, "big")
    return bytes(result)


def _build_lookup_tables() -> tuple[tuple[int, ...], ...]:
    """Сворачивает S, P и L в восемь таблиц по 256 предвычисленных слов.

    После перестановки Tau (транспонирования) байт входного вектора с индексом
    ``8 * j + i`` попадает в позицию ``j`` выходного слова с номером ``i``,
    а вклад одного байта в результат l зависит только от его значения и от
    позиции. Значит, ``LPS(a)[i] = XOR_j tables[j][a[8 * j + i]]``.
    """
    tables: list[tuple[int, ...]] = []
    for position in range(8):
        column: list[int] = []
        for value in range(256):
            substituted = PI[value]
            accumulator = 0
            for bit in range(8):
                if substituted >> (7 - bit) & 1:
                    accumulator ^= A[position * 8 + bit]
            column.append(accumulator)
        tables.append(tuple(column))
    return tuple(tables)


_LOOKUP: Final[tuple[tuple[int, ...], ...]] = _build_lookup_tables()


def lps(state: bytes) -> bytes:
    """L(P(S(a))) одним проходом по таблицам — рабочий вариант для файлов.

    Эквивалентен ``linear(permute(substitute(state)))``, но вместо 512
    проверок битов делает 64 обращения к таблице.
    """
    table0, table1, table2, table3, table4, table5, table6, table7 = _LOOKUP
    result = bytearray(BLOCK_SIZE)
    for index in range(WORDS):
        word = (
            table0[state[index]]
            ^ table1[state[index + 8]]
            ^ table2[state[index + 16]]
            ^ table3[state[index + 24]]
            ^ table4[state[index + 32]]
            ^ table5[state[index + 40]]
            ^ table6[state[index + 48]]
            ^ table7[state[index + 56]]
        )
        result[index * 8 : index * 8 + 8] = word.to_bytes(8, "big")
    return bytes(result)
