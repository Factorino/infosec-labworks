from dataclasses import dataclass

from infosec.hashing.constants import BLOCK_SIZE, ITERATION_CONSTANTS, ZERO_512
from infosec.hashing.digest import initial_value, pad_block
from infosec.hashing.primitives import block_to_vector, linear, permute, substitute, xor512


@dataclass(frozen=True, slots=True)
class TraceStep:
    """Одно промежуточное значение с подписью в обозначениях стандарта."""

    label: str
    comment: str
    value: bytes


@dataclass(frozen=True, slots=True)
class TraceSection:
    title: str
    steps: tuple[TraceStep, ...]


@dataclass(frozen=True, slots=True)
class RoundTrace:
    """Полный протокол первого вызова g_N для заданного сообщения."""

    digest_size: int
    source: str
    message_length: int
    padded: bool
    sections: tuple[TraceSection, ...]


def _lps_steps(state: bytes, prefix: str, comment: str) -> tuple[list[TraceStep], bytes]:
    """Расписывает LPS(state) на три отдельных шага и возвращает результат.

    Намеренно вызываются медленные substitute, permute и linear: быстрый
    lps считает всё сразу и промежуточных состояний не оставляет, а для
    разбора нужны как раз они.
    """
    after_s: bytes = substitute(state)
    after_p: bytes = permute(after_s)
    after_l: bytes = linear(after_p)
    steps: list[TraceStep] = [
        TraceStep(f"S{prefix}", "после подстановки Pi (преобразование S)", after_s),
        TraceStep(f"PS{prefix}", "после перестановки байтов Tau (преобразование P)", after_p),
        TraceStep(f"LPS{prefix}", comment, after_l),
    ]
    return steps, after_l


def _initial_section(state: bytes, block: bytes, padded: bool) -> TraceSection:
    note: str = "дополненный блок 0^(511-|M|)||1||M" if padded else "первые 512 бит сообщения"
    return TraceSection(
        "Исходные данные",
        (
            TraceStep("h", "начальное значение IV (раздел 6.1)", state),
            TraceStep("N", "счётчик обработанных бит, до первого блока — ноль", ZERO_512),
            TraceStep("Sigma", "контрольная сумма блоков, до первого блока — ноль", ZERO_512),
            TraceStep("m", note, block),
        ),
    )


def _key_section(state: bytes) -> tuple[TraceSection, bytes]:
    mixed: bytes = xor512(state, ZERO_512)
    steps: list[TraceStep] = [
        TraceStep("h (xor) N", "аргумент LPS при N = 0 совпадает с h", mixed)
    ]
    lps_steps, key = _lps_steps(mixed, "(h (xor) N)", "ключ K = LPS(h (xor) N)")
    steps.extend(lps_steps)
    return TraceSection("Вычисление ключа K = LPS(h (xor) N)", tuple(steps)), key


def _first_iteration_section(key: bytes, block: bytes) -> tuple[TraceSection, bytes, bytes]:
    state: bytes = xor512(key, block)
    steps: list[TraceStep] = [
        TraceStep("K[1]", "первый итерационный ключ, K[1] = K", key),
        TraceStep("X[K[1]](m)", "наложение ключа на блок сообщения", state),
    ]
    lps_steps, state = _lps_steps(state, "X[K[1]](m)", "LPSX[K[1]](m)")
    steps.extend(lps_steps)

    mixed_key: bytes = xor512(key, ITERATION_CONSTANTS[0])
    steps.append(TraceStep("K[1] (xor) C[1]", "подмешивание итерационной константы", mixed_key))
    next_key: bytes = linear(permute(substitute(mixed_key)))
    steps.append(TraceStep("K[2]", "K[2] = LPS(K[1] (xor) C[1])", next_key))

    state = xor512(state, next_key)
    steps.append(TraceStep("X[K[2]]LPSX[K[1]](m)", "состояние после первой итерации", state))
    return TraceSection("Итерация 1 шифрования E(K, m)", tuple(steps)), state, next_key


def _remaining_iterations_section(state: bytes, key: bytes) -> tuple[TraceSection, bytes]:
    steps: list[TraceStep] = []
    for number, constant in enumerate(ITERATION_CONSTANTS[1:], start=2):
        key = linear(permute(substitute(xor512(key, constant))))
        state = xor512(linear(permute(substitute(state))), key)
        steps.append(
            TraceStep(
                f"X[K[{number + 1}]]LPS...(m)",
                f"состояние после итерации {number}",
                state,
            ),
        )
    return TraceSection("Итерации 2-12 (состояние после каждой)", tuple(steps)), state


def trace_first_block(
    data: bytes,
    *,
    digest_size: int = 64,
    source: str = "строка",
) -> RoundTrace:
    """Прогоняет первый блок сообщения через g_N, запоминая все промежуточные значения.

    Порядок и подписи шагов повторяют пример из раздела 10.1 стандарта,
    поэтому полученный протокол можно сверять с ним строка за строкой.
    """
    padded: bool = len(data) < BLOCK_SIZE
    block: bytes = pad_block(data) if padded else block_to_vector(data[:BLOCK_SIZE])
    state: bytes = initial_value(digest_size)

    initial: TraceSection = _initial_section(state, block, padded=padded)
    key_section, key = _key_section(state)
    first, encrypted, round_key = _first_iteration_section(key, block)
    rest, encrypted = _remaining_iterations_section(encrypted, round_key)

    result = TraceSection(
        "Результат цикла",
        (
            TraceStep("E(K, m)", "выход блочного шифрования", encrypted),
            TraceStep(
                "g_N(h, m)",
                "E(K, m) (xor) h (xor) m — новое значение h",
                xor512(xor512(encrypted, state), block),
            ),
        ),
    )
    return RoundTrace(
        digest_size=digest_size,
        source=source,
        message_length=len(data),
        padded=padded,
        sections=(initial, key_section, first, rest, result),
    )
