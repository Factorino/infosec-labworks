from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
import re
from typing import Any, Final


# Расширение, которое программа предлагает при сохранении результата.
CHECKSUM_SUFFIX: Final[str] = ".streebog"

_RECORD: Final[re.Pattern[str]] = re.compile(
    r"^(?P<digest>[0-9a-fA-F]{64}|[0-9a-fA-F]{128})\s+\*?(?P<name>.+?)\s+(?P<algorithm>streebog\d{3})$",
)


class ChecksumFormatError(ValueError):
    def __init__(self, line_number: int, line: str) -> None:
        super().__init__(f"строка {line_number} не похожа на запись хэша: {line!r}")


class NoChecksumRecordsError(ValueError):
    def __init__(self) -> None:
        super().__init__("в файле нет ни одной записи хэша")


@dataclass(frozen=True, slots=True)
class ChecksumRecord:
    digest_size: int
    digest: str
    filename: str

    @property
    def algorithm(self) -> str:
        return f"streebog{self.digest_size * 8}"


def render_checksums(
    source: Path,
    size_in_bytes: int,
    digests: Mapping[int, bytes],
    *,
    created_at: datetime | None = None,
) -> str:
    """Собирает текст файла результата: шапку с комментариями и строки хэшей.

    Строки записаны в привычном виде утилиты sha256sum — хэш, пробел,
    звёздочка и имя файла. В конце дописано имя алгоритма, потому что
    в одном файле лежат результаты сразу для двух длин хэша.
    """
    stamp: str = (created_at or datetime.now(UTC).astimezone()).strftime("%Y-%m-%d %H:%M:%S")
    lines: list[str] = [
        "# ГОСТ Р 34.11-2012 (Стрибог) — infosec",
        f"# файл:   {source.name}",
        f"# размер: {size_in_bytes} байт",
        f"# создан: {stamp}",
    ]
    lines.extend(
        f"{digests[size].hex()} *{source.name} streebog{size * 8}" for size in sorted(digests)
    )
    return "\n".join(lines) + "\n"


def parse_checksums(text: str) -> tuple[ChecksumRecord, ...]:
    """Читает файл результата обратно, пропуская комментарии и пустые строки."""
    records: list[ChecksumRecord] = []
    for number, raw in enumerate(text.splitlines(), start=1):
        line: str = raw.strip()
        if not line or line.startswith("#"):
            continue
        match: re.Match[str] | None = _RECORD.match(line)
        if match is None:
            raise ChecksumFormatError(number, line)
        digest: str | Any = match["digest"].lower()
        records.append(
            ChecksumRecord(
                digest_size=len(digest) // 2,
                digest=digest,
                filename=match["name"],
            ),
        )
    if not records:
        raise NoChecksumRecordsError
    return tuple(records)


def compare(records: Sequence[ChecksumRecord], digests: Mapping[int, bytes]) -> dict[str, bool]:
    """Сопоставляет записи из файла с только что посчитанными хэшами."""
    return {
        record.algorithm: record.digest == digests[record.digest_size].hex()
        for record in records
        if record.digest_size in digests
    }
