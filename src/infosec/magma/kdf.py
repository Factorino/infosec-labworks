from pathlib import Path
from typing import Final

from infosec.hashing.constants import BLOCK_SIZE as HASH_BLOCK_SIZE
from infosec.hashing.digest import Streebog
from infosec.magma.constants import KEY_SIZE


# Байты-заполнители внутренней и внешней посылок HMAC (RFC 2104).
_INNER_PAD: Final[int] = 0x36
_OUTER_PAD: Final[int] = 0x5C

# Длина хэш-кода Стрибога-512, он же размер выхода HMAC, байт.
_DIGEST_SIZE: Final[int] = 64

# Число итераций PBKDF2. Р 50.1.111-2016 требует не менее 1000; больше при
# чистой реализации Стрибога на Python заметно задерживает начало работы.
DEFAULT_ITERATIONS: Final[int] = 1000

# Длина соли, байт. Стандарт требует не менее 8 байт.
SALT_SIZE: Final[int] = 16


class Hmac:
    """HMAC с хэш-функцией Стрибог-512 (Р 50.1.113-2016).

    Ключ дополняется нулями до размера блока хэш-функции, после чего
    считается H((K (xor) opad) || H((K (xor) ipad) || M)). Обе посылки
    занимают ровно один блок, поэтому их обработка выполняется один раз
    при создании объекта, а для каждого сообщения состояние копируется —
    в PBKDF2 это экономит два сжатия на итерацию.
    """

    def __init__(self, key: bytes) -> None:
        if len(key) > HASH_BLOCK_SIZE:
            key = Streebog(key, digest_size=_DIGEST_SIZE).digest()
        padded: bytes = key + bytes(HASH_BLOCK_SIZE - len(key))
        self._inner: Streebog = Streebog(
            bytes(byte ^ _INNER_PAD for byte in padded),
            digest_size=_DIGEST_SIZE,
        )
        self._outer: Streebog = Streebog(
            bytes(byte ^ _OUTER_PAD for byte in padded),
            digest_size=_DIGEST_SIZE,
        )

    def compute(self, message: bytes) -> bytes:
        inner: Streebog = self._inner.copy()
        inner.update(message)
        outer: Streebog = self._outer.copy()
        outer.update(inner.digest())
        return outer.digest()


def pbkdf2(
    password: bytes,
    salt: bytes,
    iterations: int = DEFAULT_ITERATIONS,
    length: int = _DIGEST_SIZE,
) -> bytes:
    """Вырабатывает ключ из пароля по Р 50.1.111-2016 (PBKDF2 на HMAC-Стрибог).

    Каждый блок вывода получается сложением по модулю 2 всех значений
    цепочки U_1 = HMAC(P, S || i), U_j = HMAC(P, U_(j-1)). Повторение
    HMAC нужное число раз и составляет ту самую задержку, которая делает
    перебор паролей дорогим.
    """
    hmac = Hmac(password)
    result = bytearray()
    counter = 1
    while len(result) < length:
        current: bytes = hmac.compute(salt + counter.to_bytes(4, "big"))
        block: int = int.from_bytes(current, "big")
        for _ in range(iterations - 1):
            current = hmac.compute(current)
            block ^= int.from_bytes(current, "big")
        result += block.to_bytes(_DIGEST_SIZE, "big")
        counter += 1
    return bytes(result[:length])


def derive_keys(
    password: bytes,
    salt: bytes,
    iterations: int = DEFAULT_ITERATIONS,
) -> tuple[bytes, bytes]:
    """Возвращает пару ключей: для шифрования и для имитовставки.

    Оба ключа берутся из одного вывода PBKDF2 длиной 64 байта. Разные
    ключи на разные задачи нужны, чтобы шифрование и контроль целостности
    не зависели друг от друга.
    """
    material: bytes = pbkdf2(password, salt, iterations, KEY_SIZE * 2)
    return material[:KEY_SIZE], material[KEY_SIZE:]


def read_passphrase(path: Path) -> bytes:
    """Читает пароль из файла, отбрасывая один завершающий перевод строки.

    Пароль берётся байтами, без перекодирования: файл может быть в любой
    кодировке. Перевод строки в конце отбрасывается — иначе пароль,
    набранный в текстовом редакторе, не совпал бы с тем же паролем,
    введённым с клавиатуры.
    """
    data: bytes = path.read_bytes()
    for ending in (b"\r\n", b"\n", b"\r"):
        if data.endswith(ending):
            return data[: -len(ending)]
    return data
