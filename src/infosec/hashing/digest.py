"""Процедура вычисления хэш-кода (раздел 9) в виде hashlib-подобного объекта."""

from collections.abc import Callable, Iterable, Mapping
from copy import copy
from pathlib import Path
from typing import Final, Self

from infosec.hashing.constants import BLOCK_SIZE, IV_256, IV_512, ZERO_512
from infosec.hashing.primitives import add512, block_to_vector, int_to_vector
from infosec.hashing.streebog import compress


#: Допустимые длины хэш-кода в байтах: 256 и 512 бит.
DIGEST_SIZES: Final[tuple[int, ...]] = (32, 64)

#: Приращение счётчика N на каждый полный блок — 512 бит.
_FULL_BLOCK_BITS: Final[bytes] = int_to_vector(BLOCK_SIZE * 8)

#: Размер порции при чтении файла: кратен блоку, чтобы буфер не рос.
DEFAULT_CHUNK_SIZE: Final[int] = 1 << 16


class UnsupportedDigestSizeError(ValueError):
    def __init__(self, digest_size: int) -> None:
        super().__init__(
            f"длина хэш-кода {digest_size} не поддерживается: "
            f"допустимы {', '.join(str(size) for size in DIGEST_SIZES)} байт",
        )


class HashingCancelledError(RuntimeError):
    def __init__(self) -> None:
        super().__init__("вычисление хэша прервано")


def initial_value(digest_size: int) -> bytes:
    """IV из раздела 6.1: 0^512 для 512 бит и (00000001)^64 для 256."""
    if digest_size == 64:
        return IV_512
    if digest_size == 32:
        return IV_256
    raise UnsupportedDigestSizeError(digest_size)


def pad_block(tail: bytes) -> bytes:
    """Шаг 3.1: m := 0^(511-|M|) || 1 || M для неполного блока.

    Хвост сообщения занимает младшие байты вектора, сразу слева от него
    ставится единичный бит, остальное — нули.
    """
    return bytes(BLOCK_SIZE - len(tail) - 1) + b"\x01" + block_to_vector(tail)


class Streebog:
    """Хэш-функция ГОСТ Р 34.11-2012 с интерфейсом в духе :mod:`hashlib`."""

    #: Размер блока в байтах — как у объектов hashlib.
    block_size: Final[int] = BLOCK_SIZE

    def __init__(self, data: bytes = b"", *, digest_size: int = 64) -> None:
        self._hash: bytes = initial_value(digest_size)
        self._digest_size: int = digest_size
        self._counter: bytes = ZERO_512
        self._checksum: bytes = ZERO_512
        self._buffer: bytes = b""
        if data:
            self.update(data)

    @property
    def digest_size(self) -> int:
        return self._digest_size

    @property
    def name(self) -> str:
        return f"streebog{self._digest_size * 8}"

    def update(self, data: bytes) -> None:
        """Шаг 2: поглощает все полные блоки, хвост оставляет в буфере."""
        buffer = self._buffer + data if self._buffer else bytes(data)
        limit = len(buffer) - len(buffer) % BLOCK_SIZE
        for offset in range(0, limit, BLOCK_SIZE):
            self._absorb(block_to_vector(buffer[offset : offset + BLOCK_SIZE]))
        self._buffer = buffer[limit:]

    def _absorb(self, block: bytes) -> None:
        self._hash = compress(self._hash, self._counter, block)
        self._counter = add512(self._counter, _FULL_BLOCK_BITS)
        self._checksum = add512(self._checksum, block)

    def _finalize(self) -> bytes:
        """Шаг 3: дополняет остаток, добавляет N и Sigma, усекает результат.

        Возвращает MSB_n(h) в порядке вектора стандарта — старший байт первым.
        """
        tail = self._buffer
        block = pad_block(tail)
        state = compress(self._hash, self._counter, block)
        counter = add512(self._counter, int_to_vector(len(tail) * 8))
        checksum = add512(self._checksum, block)
        state = compress(state, ZERO_512, counter)
        state = compress(state, ZERO_512, checksum)
        return state[: self._digest_size]

    def digest(self) -> bytes:
        """Хэш-код в том порядке байтов, который выдают рабочие инструменты.

        Стандарт печатает векторы справа налево, поэтому его пример
        ``H(M1) = 00557be5...`` и вывод openssl / онлайн-калькуляторов
        ``9d151eef...`` — это одно и то же значение, записанное с разных
        концов. Здесь возвращается общепринятая запись, чтобы результат
        можно было сверить с посторонним инструментом байт в байт;
        запись стандарта доступна как :meth:`standard_digest`.
        """
        return self._finalize()[::-1]

    def standard_digest(self) -> bytes:
        """Хэш-код в записи стандарта (как в примерах RFC 6986)."""
        return self._finalize()

    def hexdigest(self) -> str:
        return self.digest().hex()

    def standard_hexdigest(self) -> str:
        return self.standard_digest().hex()

    def copy(self) -> Self:
        """Независимый снимок текущего состояния.

        Всё состояние — неизменяемые bytes, поэтому поверхностной копии
        достаточно: присваивания в клоне не задевают оригинал.
        """
        return copy(self)


def streebog256(data: bytes = b"") -> Streebog:
    return Streebog(data, digest_size=32)


def streebog512(data: bytes = b"") -> Streebog:
    return Streebog(data, digest_size=64)


def hash_bytes(data: bytes, digest_sizes: Iterable[int] = DIGEST_SIZES) -> dict[int, bytes]:
    return {size: Streebog(data, digest_size=size).digest() for size in digest_sizes}


def hash_file(
    path: Path,
    digest_sizes: Iterable[int] = DIGEST_SIZES,
    *,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    on_progress: Callable[[int], None] | None = None,
    is_cancelled: Callable[[], bool] | None = None,
) -> Mapping[int, bytes]:
    """Хэширует файл по частям, не поднимая его целиком в память.

    ``on_progress`` вызывается с общим числом прочитанных байтов, а
    ``is_cancelled`` опрашивается между порциями: если он вернёт истину,
    вычисление прерывается :class:`HashingCancelledError`.
    """
    hashers = {size: Streebog(digest_size=size) for size in digest_sizes}
    processed = 0
    with path.open("rb") as stream:
        while chunk := stream.read(chunk_size):
            if is_cancelled is not None and is_cancelled():
                raise HashingCancelledError
            for hasher in hashers.values():
                hasher.update(chunk)
            processed += len(chunk)
            if on_progress is not None:
                on_progress(processed)
    return {size: hasher.digest() for size, hasher in hashers.items()}
