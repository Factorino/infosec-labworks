from infosec.magma.cipher import Magma
from infosec.magma.constants import BLOCK_SIZE


class InvalidSyncSizeError(ValueError):
    def __init__(self, size: int) -> None:
        super().__init__(
            f"длина синхропосылки {size} байт: требуется положительное число, "
            f"кратное {BLOCK_SIZE}",
        )


def _xor(left: bytes, right: bytes) -> bytes:
    return bytes(first ^ second for first, second in zip(left, right, strict=True))


class CipherFeedback:
    """Гаммирование с обратной связью по шифртексту.

    Режим описан в п. 2.5 ГОСТ 28147-89 и в п. 5.5 ГОСТ Р 34.13-2015.
    Гамма получается шифрованием старших n бит регистра обратной связи,
    а сам регистр после каждого блока сдвигается влево, и справа в него
    дописывается только что полученный блок шифртекста:

        Г_i = E_K(MSB_n(R_i)),  C_i = P_i (xor) Г_i,
        R_1 = S,  R_(i+1) = LSB_(m-n)(R_i) || C_i.

    Размер регистра m задаётся длиной синхропосылки. При m = n это в
    точности гаммирование с обратной связью ГОСТ 28147-89; значение
    m = 2n встречается в контрольных примерах ГОСТ Р 34.13-2015.

    Данные передаются по частям методом update, последний неполный блок
    обрабатывается в finalize укороченной гаммой. При расшифровании
    в регистр попадает входной блок, а не выходной, — обратная связь
    в обоих направлениях идёт по шифртексту.
    """

    block_size: int = BLOCK_SIZE

    def __init__(self, key: bytes, sync: bytes, *, decrypting: bool = False) -> None:
        if not sync or len(sync) % BLOCK_SIZE != 0:
            raise InvalidSyncSizeError(len(sync))
        self._cipher: Magma = Magma(key)
        self._register: bytearray = bytearray(sync)
        self._decrypting: bool = decrypting
        self._buffer: bytes = b""

    def update(self, data: bytes) -> bytes:
        """Обрабатывает все полные блоки, неполный хвост оставляет в буфере."""
        buffer: bytes = self._buffer + data
        limit: int = len(buffer) - len(buffer) % BLOCK_SIZE
        result = bytearray()
        for offset in range(0, limit, BLOCK_SIZE):
            block: bytes = buffer[offset : offset + BLOCK_SIZE]
            processed: bytes = _xor(block, self._gamma())
            self._feed(block if self._decrypting else processed)
            result += processed
        self._buffer = buffer[limit:]
        return bytes(result)

    def finalize(self) -> bytes:
        """Дошифровывает остаток короче блока, укорачивая гамму по его длине."""
        tail: bytes = self._buffer
        self._buffer = b""
        if not tail:
            return b""
        return _xor(tail, self._gamma()[: len(tail)])

    def _gamma(self) -> bytes:
        return self._cipher.encrypt_block(bytes(self._register[:BLOCK_SIZE]))

    def _feed(self, block: bytes) -> None:
        del self._register[:BLOCK_SIZE]
        self._register += block


def encrypt(key: bytes, sync: bytes, data: bytes) -> bytes:
    cipher = CipherFeedback(key, sync)
    return cipher.update(data) + cipher.finalize()


def decrypt(key: bytes, sync: bytes, data: bytes) -> bytes:
    cipher = CipherFeedback(key, sync, decrypting=True)
    return cipher.update(data) + cipher.finalize()
