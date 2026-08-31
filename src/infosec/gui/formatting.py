"""Форматирование значений для показа в интерфейсе и для выгрузки в отчёт."""

from infosec.hashing.trace import RoundTrace


#: Сколько байтов вектора печатается в одной строке — как в примерах стандарта.
BYTES_PER_LINE = 16

_UNITS = ("Б", "КиБ", "МиБ", "ГиБ", "ТиБ")


def format_hex_block(value: bytes, bytes_per_line: int = BYTES_PER_LINE) -> str:
    """Разбивает шестнадцатеричную запись на строки по 16 байт."""
    text = value.hex()
    step = bytes_per_line * 2
    return "\n".join(text[start : start + step] for start in range(0, len(text), step))


def format_size(size_in_bytes: int) -> str:
    """«24 576 байт (24,0 КиБ)» — точное число плюс привычная единица."""
    exact = f"{size_in_bytes:,}".replace(",", " ")
    if size_in_bytes < 1024:
        return f"{exact} байт"
    value = float(size_in_bytes)
    unit_index = 0
    while value >= 1024 and unit_index < len(_UNITS) - 1:
        value /= 1024
        unit_index += 1
    human = f"{value:.1f}".replace(".", ",")
    return f"{exact} байт ({human} {_UNITS[unit_index]})"


def format_duration(seconds: float) -> str:
    if seconds < 1:
        return f"{seconds * 1000:.0f} мс"
    return f"{seconds:.2f} с".replace(".", ",")


def format_speed(size_in_bytes: int, seconds: float) -> str:
    if seconds <= 0:
        return "—"
    per_second = size_in_bytes / seconds / 1024
    return f"{per_second:.0f} КиБ/с"


def format_trace(trace: RoundTrace) -> str:
    """Собирает протокол одного цикла в текст, пригодный для вставки в отчёт."""
    padding = (
        "блок дополнен до 512 бит по шагу 3.1"
        if trace.padded
        else "взяты первые 512 бит сообщения"
    )
    lines = [
        "Расчёт данных по одному циклу алгоритма ГОСТ Р 34.11-2012 («Стрибог»)",
        "",
        f"Длина хэш-кода: {trace.digest_size * 8} бит",
        f"Источник данных: {trace.source}",
        f"Длина сообщения: {trace.message_length} байт, {padding}",
        "",
        "Обозначения соответствуют разделам 6-8 стандарта: X[k] — наложение ключа,",
        "S — подстановка Pi, P — перестановка Tau, L — умножение на матрицу A.",
    ]
    for section in trace.sections:
        lines.extend(("", f"=== {section.title} ===", ""))
        for step in section.steps:
            lines.append(f"{step.label} — {step.comment}")
            lines.extend(f"    {chunk}" for chunk in format_hex_block(step.value).splitlines())
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"
