from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
import secrets
from typing import BinaryIO, Final

from infosec.magma.cfb import CipherFeedback
from infosec.magma.constants import BLOCK_SIZE
from infosec.magma.kdf import DEFAULT_ITERATIONS, SALT_SIZE, derive_keys
from infosec.magma.mac import Imita


# Расширение, которое программа предлагает для зашифрованного файла.
CONTAINER_SUFFIX: Final[str] = ".magma"

# Сигнатура и версия формата: по ним программа узнаёт свой файл.
_SIGNATURE: Final[bytes] = b"MAGMA-01"

# Обозначение режима в заголовке. Реализован один режим, но поле оставлено:
# по нему файл, зашифрованный другим режимом, будет отвергнут осмысленно.
_MODE_CFB: Final[int] = 0x01

# Длина имитовставки, байт (полный блок).
MAC_SIZE: Final[int] = BLOCK_SIZE

# Размер порции при чтении файла. Кратен размеру блока, чтобы в буфере
# шифратора не накапливался хвост.
DEFAULT_CHUNK_SIZE: Final[int] = 1 << 16

# Разрядность числовых полей заголовка, байт.
_ITERATIONS_FIELD: Final[int] = 4
_LENGTH_FIELD: Final[int] = 8
_NAME_FIELD: Final[int] = 2

# Предельная длина имени исходного файла в заголовке, байт.
_MAX_NAME: Final[int] = (1 << (_NAME_FIELD * 8)) - 1


class ContainerError(ValueError):
    pass


class NotAContainerError(ContainerError):
    def __init__(self) -> None:
        super().__init__("файл не похож на зашифрованный этой программой")


class UnsupportedModeError(ContainerError):
    def __init__(self, mode: int) -> None:
        super().__init__(f"в заголовке указан неизвестный режим шифрования {mode:#04x}")


class DamagedContainerError(ContainerError):
    def __init__(self) -> None:
        super().__init__("заголовок файла оборван")


class IntegrityError(ContainerError):
    def __init__(self) -> None:
        super().__init__(
            "имитовставка не совпала: либо пароль неверен, либо файл повреждён",
        )


class CancelledError(RuntimeError):
    def __init__(self) -> None:
        super().__init__("обработка файла прервана")


@dataclass(frozen=True, slots=True)
class Header:
    """Служебные данные, записанные перед шифртекстом."""

    iterations: int
    salt: bytes
    sync: bytes
    plaintext_size: int
    original_name: str
    mac: bytes


@dataclass(frozen=True, slots=True)
class Result:
    """Сведения о завершённой обработке файла — для показа в интерфейсе."""

    source_size: int
    target_size: int
    sync: bytes
    mac: bytes
    original_name: str


def _pack_header(header: Header) -> bytes:
    """Собирает заголовок без поля имитовставки: она дописывается отдельно."""
    name: bytes = header.original_name.encode()[:_MAX_NAME]
    return b"".join(
        (
            _SIGNATURE,
            bytes((_MODE_CFB,)),
            header.iterations.to_bytes(_ITERATIONS_FIELD, "big"),
            header.salt,
            header.sync,
            header.plaintext_size.to_bytes(_LENGTH_FIELD, "big"),
            len(name).to_bytes(_NAME_FIELD, "big"),
            name,
        ),
    )


def _read_exactly(stream: BinaryIO, size: int) -> bytes:
    data: bytes = stream.read(size)
    if len(data) != size:
        raise DamagedContainerError
    return data


def _load_header(stream: BinaryIO) -> tuple[Header, bytes]:
    """Читает заголовок и возвращает его вместе с исходными байтами.

    Байты нужны в неизменном виде: имитовставка считается по заголовку
    и шифртексту, поэтому подмена любого поля будет замечена.
    """
    if stream.read(len(_SIGNATURE)) != _SIGNATURE:
        raise NotAContainerError
    mode: int = _read_exactly(stream, 1)[0]
    if mode != _MODE_CFB:
        raise UnsupportedModeError(mode)
    iterations: int = int.from_bytes(_read_exactly(stream, _ITERATIONS_FIELD), "big")
    salt: bytes = _read_exactly(stream, SALT_SIZE)
    sync: bytes = _read_exactly(stream, BLOCK_SIZE)
    plaintext_size: int = int.from_bytes(_read_exactly(stream, _LENGTH_FIELD), "big")
    name_size: int = int.from_bytes(_read_exactly(stream, _NAME_FIELD), "big")
    name: bytes = _read_exactly(stream, name_size)
    mac: bytes = _read_exactly(stream, MAC_SIZE)
    header = Header(
        iterations=iterations,
        salt=salt,
        sync=sync,
        plaintext_size=plaintext_size,
        original_name=name.decode(errors="replace"),
        mac=mac,
    )
    return header, _pack_header(header)


def read_header(path: Path) -> Header:
    """Читает заголовок, не расшифровывая файл и не спрашивая пароль."""
    with path.open("rb") as stream:
        header, _ = _load_header(stream)
    return header


def _ensure_running(is_cancelled: Callable[[], bool] | None) -> None:
    if is_cancelled is not None and is_cancelled():
        raise CancelledError


def encrypt_file(
    source: Path,
    target: Path,
    password: bytes,
    *,
    iterations: int = DEFAULT_ITERATIONS,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    on_progress: Callable[[int], None] | None = None,
    is_cancelled: Callable[[], bool] | None = None,
) -> Result:
    """Зашифровывает файл и записывает результат вместе со служебным заголовком.

    Соль и синхропосылка каждый раз новые, поэтому один и тот же файл под
    одним и тем же паролем даёт разный шифртекст. Имитовставка считается
    по заголовку и шифртексту и дописывается в отведённое ей место, когда
    файл прочитан до конца.
    """
    salt: bytes = secrets.token_bytes(SALT_SIZE)
    sync: bytes = secrets.token_bytes(BLOCK_SIZE)
    size: int = source.stat().st_size
    header = Header(
        iterations=iterations,
        salt=salt,
        sync=sync,
        plaintext_size=size,
        original_name=source.name,
        mac=bytes(MAC_SIZE),
    )
    packed: bytes = _pack_header(header)

    cipher_key, mac_key = derive_keys(password, salt, iterations)
    _ensure_running(is_cancelled)
    stream = CipherFeedback(cipher_key, sync)
    imita = Imita(mac_key)
    imita.update(packed)

    processed = 0
    try:
        with source.open("rb") as reader, target.open("wb") as writer:
            writer.write(packed)
            writer.write(bytes(MAC_SIZE))
            while chunk := reader.read(chunk_size):
                _ensure_running(is_cancelled)
                encrypted: bytes = stream.update(chunk)
                imita.update(encrypted)
                writer.write(encrypted)
                processed += len(chunk)
                if on_progress is not None:
                    on_progress(processed)
            tail: bytes = stream.finalize()
            imita.update(tail)
            writer.write(tail)
            mac: bytes = imita.digest(MAC_SIZE)
            writer.seek(len(packed))
            writer.write(mac)
            target_size: int = len(packed) + MAC_SIZE + size
    except (OSError, CancelledError):
        target.unlink(missing_ok=True)
        raise
    return Result(
        source_size=size,
        target_size=target_size,
        sync=sync,
        mac=mac,
        original_name=source.name,
    )


def decrypt_file(
    source: Path,
    target: Path,
    password: bytes,
    *,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    on_progress: Callable[[int], None] | None = None,
    is_cancelled: Callable[[], bool] | None = None,
) -> Result:
    """Проверяет имитовставку и только после этого расшифровывает файл.

    Файл читается дважды: сначала целиком считается имитовставка, и лишь
    когда она сошлась, начинается запись открытого текста. При таком
    порядке неверный пароль или испорченный байт не оставляют после себя
    файла с мусором. Индикатор прогресса учитывает оба прохода.
    """
    with source.open("rb") as stream:
        header, packed = _load_header(stream)
        start: int = len(packed) + MAC_SIZE
        cipher_key, mac_key = derive_keys(password, header.salt, header.iterations)
        _ensure_running(is_cancelled)

        imita = Imita(mac_key)
        imita.update(packed)
        processed = 0
        while chunk := stream.read(chunk_size):
            _ensure_running(is_cancelled)
            imita.update(chunk)
            processed += len(chunk)
            if on_progress is not None:
                on_progress(processed)
        if imita.digest(MAC_SIZE) != header.mac:
            raise IntegrityError

        stream.seek(start)
        cipher = CipherFeedback(cipher_key, header.sync, decrypting=True)
        size = 0
        try:
            with target.open("wb") as writer:
                while chunk := stream.read(chunk_size):
                    _ensure_running(is_cancelled)
                    decrypted: bytes = cipher.update(chunk)
                    writer.write(decrypted)
                    size += len(chunk)
                    processed += len(chunk)
                    if on_progress is not None:
                        on_progress(processed)
                writer.write(cipher.finalize())
        except (OSError, CancelledError):
            target.unlink(missing_ok=True)
            raise
    return Result(
        source_size=source.stat().st_size,
        target_size=size,
        sync=header.sync,
        mac=header.mac,
        original_name=header.original_name,
    )
