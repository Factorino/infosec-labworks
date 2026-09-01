from dataclasses import dataclass

from infosec.magma.cipher import add32, g, rotate, round_keys, substitute
from infosec.magma.constants import BLOCK_SIZE, PI, ROTATION, ROUNDS, WORD_MASK, WORD_SIZE


@dataclass(frozen=True, slots=True)
class TraceStep:
    """Одно промежуточное значение с подписью в обозначениях стандарта."""

    label: str
    comment: str
    value: str


@dataclass(frozen=True, slots=True)
class TraceSection:
    title: str
    steps: tuple[TraceStep, ...]


@dataclass(frozen=True, slots=True)
class CycleTrace:
    """Протокол одного цикла гаммирования с обратной связью."""

    source: str
    sections: tuple[TraceSection, ...]


def _word(value: int) -> str:
    return value.to_bytes(WORD_SIZE, "big").hex()


def _block(left: int, right: int) -> str:
    return f"{_word(left)} {_word(right)}"


def _nibbles(value: int, after: int) -> str:
    """Расписывает преобразование t по тетрадам: что подано и что получено.

    Тетрады пронумерованы от младшей, номер тетрады совпадает с номером
    подстановки: Pi_0 работает с младшей тетрадой, Pi_7 — со старшей.
    """
    numbers: list[str] = []
    source: list[str] = []
    result: list[str] = []
    for index in reversed(range(len(PI))):
        numbers.append(f"{index:x}")
        source.append(f"{value >> (4 * index) & 0xF:x}")
        result.append(f"{after >> (4 * index) & 0xF:x}")
    return "\n".join(
        (
            "тетрада:    " + "  ".join(numbers),
            "вход:       " + "  ".join(source),
            "Pi_i(вход): " + "  ".join(result),
        ),
    )


def _initial_section(key: bytes, sync: bytes, block: bytes, keys: tuple[int, ...]) -> TraceSection:
    return TraceSection(
        "Исходные данные",
        (
            TraceStep("K", "ключ шифрования, 256 бит", key.hex()),
            TraceStep(
                "K1..K8",
                "части ключа, они же итерационные ключи раундов 1-8",
                " ".join(_word(value) for value in keys[:8]),
            ),
            TraceStep("S", "синхропосылка, начальное содержимое регистра R1", sync.hex()),
            TraceStep("P1", "первый блок открытого текста", block.hex()),
        ),
    )


def _first_round_section(left: int, right: int, round_key: int) -> tuple[TraceSection, int, int]:
    """Расписывает первый раунд шифрования по шагам преобразования g."""
    added: int = add32(right, round_key)
    replaced: int = substitute(added)
    rotated: int = rotate(replaced)
    mixed: int = left ^ rotated
    steps: tuple[TraceStep, ...] = (
        TraceStep("a1", "старшая половина блока", _word(left)),
        TraceStep("a0", "младшая половина блока, к ней применяется g", _word(right)),
        TraceStep("K1", "итерационный ключ первого раунда", _word(round_key)),
        TraceStep("a0 [+] K1", "сложение по модулю 2^32", _word(added)),
        TraceStep(
            "t(a0 [+] K1)",
            "подстановка тетрад по таблице Pi",
            f"{_word(replaced)}\n{_nibbles(added, replaced)}",
        ),
        TraceStep(
            "g[K1](a0)",
            f"циклический сдвиг влево на {ROTATION} разрядов",
            _word(rotated),
        ),
        TraceStep("g[K1](a0) (xor) a1", "сложение с левой половиной по модулю 2", _word(mixed)),
        TraceStep("(a1, a0) после раунда 1", "половины меняются местами", _block(right, mixed)),
    )
    return TraceSection("Раунд 1 шифрования", steps), right, mixed


def _remaining_rounds_section(
    left: int,
    right: int,
    keys: tuple[int, ...],
) -> tuple[TraceSection, int, int]:
    """Прогоняет раунды 2-32, запоминая состояние после каждого.

    Последний раунд отличается: половины не переставляются, поэтому
    расшифрование получается тем же преобразованием с обратным порядком
    итерационных ключей.
    """
    steps: list[TraceStep] = []
    for number in range(2, ROUNDS + 1):
        round_key: int = keys[number - 1]
        mixed: int = left ^ g(round_key, right)
        if number == ROUNDS:
            left = mixed
            comment = "последний раунд, половины не переставляются"
        else:
            left, right = right, mixed
            comment = f"итерационный ключ {_word(round_key)}"
        steps.append(TraceStep(f"раунд {number}", comment, _block(left, right)))
    return TraceSection("Раунды 2-32 (состояние после каждого)", tuple(steps)), left, right


def trace_cycle(key: bytes, sync: bytes, block: bytes, source: str) -> CycleTrace:
    """Прогоняет один цикл гаммирования с ОС, запоминая промежуточные значения.

    Цикл состоит из выработки гаммы шифрованием содержимого регистра
    обратной связи, наложения гаммы на блок открытого текста и сдвига
    регистра. Шифрование расписано по раундам: первый — по шагам
    преобразования g, остальные — состоянием после каждого раунда.
    """
    keys: tuple[int, ...] = round_keys(key)
    value: int = int.from_bytes(sync[:BLOCK_SIZE], "big")
    left: int = value >> (WORD_SIZE * 8)
    right: int = value & WORD_MASK

    initial: TraceSection = _initial_section(key, sync, block, keys)
    first, left, right = _first_round_section(left, right, keys[0])
    rest, left, right = _remaining_rounds_section(left, right, keys)

    gamma: bytes = ((left << (WORD_SIZE * 8)) | right).to_bytes(BLOCK_SIZE, "big")
    encrypted: bytes = bytes(plain ^ mask for plain, mask in zip(block, gamma, strict=True))
    register: bytes = sync[BLOCK_SIZE:] + encrypted
    result = TraceSection(
        "Результат цикла",
        (
            TraceStep("Г1 = E_K(MSB_n(R1))", "гамма — результат шифрования", gamma.hex()),
            TraceStep("C1 = P1 (xor) Г1", "блок шифртекста", encrypted.hex()),
            TraceStep(
                "R2 = LSB(R1) || C1",
                "новое содержимое регистра обратной связи",
                register.hex(),
            ),
        ),
    )
    return CycleTrace(source=source, sections=(initial, first, rest, result))
