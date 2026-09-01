from typing import Final

from infosec.magma.cipher import Magma
from infosec.magma.constants import BLOCK_SIZE


# Двоичное представление неприводимого многочлена, по которому строятся
# вспомогательные ключи K1 и K2. Для блока в 64 бита это x^4+x^3+x+1.
_POLYNOMIAL: Final[int] = 0b11011

# Первый байт дополнения неполного блока по процедуре 3 (п. 4.1.3):
# после данных ставится единичный бит, остальное — нули.
_PADDING: Final[int] = 0x80

_BLOCK_BITS: Final[int] = BLOCK_SIZE * 8


class InvalidMacSizeError(ValueError):
    def __init__(self, size: int) -> None:
        super().__init__(
            f"длина имитовставки {size} байт: допустимо от 1 до {BLOCK_SIZE}",
        )


def _xor(left: bytes, right: bytes) -> bytes:
    return bytes(first ^ second for first, second in zip(left, right, strict=True))


def _shift(value: bytes) -> bytes:
    """Умножает значение на x в поле GF(2^64): сдвиг влево с приведением."""
    number: int = int.from_bytes(value, "big")
    shifted: int = number << 1
    if number >> (_BLOCK_BITS - 1):
        shifted ^= _POLYNOMIAL
    return (shifted & ((1 << _BLOCK_BITS) - 1)).to_bytes(BLOCK_SIZE, "big")


class Imita:
    """Выработка имитовставки по разделу 5.6 ГОСТ Р 34.13-2015.

    Блоки сообщения складываются с накопленным значением и шифруются
    один за другим, как в режиме простой замены с зацеплением. Последний
    блок дополнительно складывается со вспомогательным ключом: с K1, если
    он полный, и с K2, если его пришлось дополнить. Оба ключа получаются
    из R = E_K(0) последовательным умножением на x в поле GF(2^64), что
    и защищает от подмены длины сообщения.
    """

    def __init__(self, key: bytes) -> None:
        self._cipher: Magma = Magma(key)
        self._first: bytes = _shift(self._cipher.encrypt_block(bytes(BLOCK_SIZE)))
        self._second: bytes = _shift(self._first)
        self._state: bytes = bytes(BLOCK_SIZE)
        self._buffer: bytes = b""

    def update(self, data: bytes) -> None:
        """Поглощает данные, придерживая последний блок до вызова digest.

        Придержать блок необходимо: пока не известно, что он последний,
        нельзя решить, складывать его с K1 или с K2.
        """
        buffer: bytes = self._buffer + data
        limit: int = (max(len(buffer) - 1, 0) // BLOCK_SIZE) * BLOCK_SIZE
        for offset in range(0, limit, BLOCK_SIZE):
            self._absorb(buffer[offset : offset + BLOCK_SIZE])
        self._buffer = buffer[limit:]

    def digest(self, size: int = BLOCK_SIZE) -> bytes:
        """Возвращает старшие size байт имитовставки, не завершая накопление."""
        if not 1 <= size <= BLOCK_SIZE:
            raise InvalidMacSizeError(size)
        tail: bytes = self._buffer
        if len(tail) == BLOCK_SIZE:
            block: bytes = _xor(tail, self._first)
        else:
            padded: bytes = tail + bytes([_PADDING]) + bytes(BLOCK_SIZE - len(tail) - 1)
            block = _xor(padded, self._second)
        return self._cipher.encrypt_block(_xor(self._state, block))[:size]

    def hexdigest(self, size: int = BLOCK_SIZE) -> str:
        return self.digest(size).hex()

    def _absorb(self, block: bytes) -> None:
        self._state = self._cipher.encrypt_block(_xor(self._state, block))


def mac(key: bytes, data: bytes, size: int = BLOCK_SIZE) -> bytes:
    imita = Imita(key)
    imita.update(data)
    return imita.digest(size)
