from typing import Final

from infosec.magma.trace import CycleTrace


_UNITS: Final[tuple[str, ...]] = ("Б", "КиБ", "МиБ", "ГиБ", "ТиБ")


def format_size(size_in_bytes: int) -> str:
    exact: str = f"{size_in_bytes:,}".replace(",", " ")
    if size_in_bytes < 1024:
        return f"{exact} байт"
    value = float(size_in_bytes)
    unit_index = 0
    while value >= 1024 and unit_index < len(_UNITS) - 1:
        value /= 1024
        unit_index += 1
    human: str = f"{value:.1f}".replace(".", ",")
    return f"{exact} байт ({human} {_UNITS[unit_index]})"


def format_duration(seconds: float) -> str:
    if seconds < 1:
        return f"{seconds * 1000:.0f} мс"
    return f"{seconds:.2f} с".replace(".", ",")


def format_speed(size_in_bytes: int, seconds: float) -> str:
    if seconds <= 0:
        return "—"
    per_second: float = size_in_bytes / seconds / 1024
    return f"{per_second:.0f} КиБ/с"


def format_trace(trace: CycleTrace) -> str:
    lines: list[str] = [
        "Расчёт данных по одному циклу алгоритма ГОСТ Р 34.12-2018 («Магма»)",
        "Режим гаммирования с обратной связью по шифртексту",
        "",
        f"Источник данных: {trace.source}",
        "",
        "Обозначения соответствуют разделам 4 и 5 ГОСТ Р 34.12-2015 и разделу 5.5",
        "ГОСТ Р 34.13-2015: [+] — сложение по модулю 2^32, t — подстановка тетрад,",
        "<<< — циклический сдвиг влево, E_K — шифрование блока на ключе K.",
    ]
    for section in trace.sections:
        lines.extend(("", f"=== {section.title} ===", ""))
        for step in section.steps:
            lines.append(f"{step.label} — {step.comment}")
            lines.extend(f"    {chunk}" for chunk in step.value.splitlines())
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"
