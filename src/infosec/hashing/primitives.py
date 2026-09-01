from typing import Final

from infosec.hashing.constants import BLOCK_SIZE, PI, TAU, A


# Модуль, по которому складываются счётчик N и контрольная сумма Sigma.
MODULUS_512: Final[int] = 1 << 512

# Число 64-битных слов в векторе V_512.
WORDS: Final[int] = BLOCK_SIZE // 8


def block_to_vector(chunk: bytes) -> bytes:
    """Переставляет байты прочитанной порции в порядок вектора стандарта.

    Внутри всего пакета вектор V_512 — это 64 байта, записанные так же,
    как они печатаются в стандарте: байт с индексом 0 старший. Сообщение
    же стандарт дописывает справа налево (шаг 2.2: M = M' || m), поэтому
    первый прочитанный байт файла должен стать младшим байтом вектора —
    для этого порцию достаточно развернуть.
    """
    return chunk[::-1]


def vector_to_int(vector: bytes) -> int:
    return int.from_bytes(vector, "big")


def int_to_vector(value: int) -> bytes:
    return (value % MODULUS_512).to_bytes(BLOCK_SIZE, "big")


def xor512(left: bytes, right: bytes) -> bytes:
    """X[k](a) = k (xor) a — наложение ключа сложением по модулю 2."""
    return (vector_to_int(left) ^ vector_to_int(right)).to_bytes(BLOCK_SIZE, "big")


def add512(left: bytes, right: bytes) -> bytes:
    """Складывает два вектора как целые числа по модулю 2^512."""
    return int_to_vector(vector_to_int(left) + vector_to_int(right))


def substitute(state: bytes) -> bytes:
    """S — подстановка Pi, применённая к каждому из 64 байтов по отдельности."""
    return state.translate(PI)


def permute(state: bytes) -> bytes:
    """P — перестановка байтов по таблице Tau (транспонирование матрицы 8x8)."""
    return bytes(state[TAU[index]] for index in range(BLOCK_SIZE))


def linear(state: bytes) -> bytes:
    """L — умножение каждого из восьми 64-битных слов на матрицу A над GF(2).

    Определение из раздела 6.4 записано напрямую: для каждого единичного
    бита слова в результат подмешивается соответствующая строка матрицы.
    Старшему биту отвечает строка A[0], младшему — A[63].
    """
    result = bytearray(BLOCK_SIZE)
    for word_index in range(WORDS):
        offset: int = word_index * 8
        word: int = int.from_bytes(state[offset : offset + 8], "big")
        accumulator = 0
        for bit in range(64):
            if word >> (63 - bit) & 1:
                accumulator ^= A[bit]
        result[offset : offset + 8] = accumulator.to_bytes(8, "big")
    return bytes(result)


def _build_lookup_tables() -> tuple[tuple[int, ...], ...]:
    """Заранее считает восемь таблиц по 256 слов, сворачивающих S, P и L вместе.

    Перестановка Tau — это транспонирование, поэтому байт входного вектора
    с индексом 8 * j + i попадает в позицию j выходного слова с номером i.
    Вклад одного байта в результат преобразования l зависит только от его
    значения и от позиции в слове, поэтому вклады считаются один раз для
    всех 256 значений байта и всех восьми позиций, а дальше складываются
    готовые числа: LPS(a)[i] = XOR по j от tables[j][a[8 * j + i]].
    """
    tables: list[tuple[int, ...]] = []
    for position in range(8):
        column: list[int] = []
        for value in range(256):
            substituted: int = PI[value]
            accumulator = 0
            for bit in range(8):
                if substituted >> (7 - bit) & 1:
                    accumulator ^= A[position * 8 + bit]
            column.append(accumulator)
        tables.append(tuple(column))
    return tuple(tables)


_LOOKUP: Final[tuple[tuple[int, ...], ...]] = _build_lookup_tables()


def lps(state: bytes) -> bytes:
    """Считает L(P(S(a))) одним проходом по таблицам.

    Результат тот же, что у linear(permute(substitute(state))), но вместо
    512 проверок отдельных битов выполняется 64 обращения к таблице.
    При хэшировании файлов работает эта версия, а отдельные S, P и L
    остаются для разбора одного цикла и для проверки эквивалентности.
    """
    table0, table1, table2, table3, table4, table5, table6, table7 = _LOOKUP
    result = bytearray(BLOCK_SIZE)
    for index in range(WORDS):
        word: int = (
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
