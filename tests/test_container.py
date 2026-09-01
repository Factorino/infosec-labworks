import os
from pathlib import Path
from typing import Final

import pytest

from infosec.container import (
    CancelledError,
    DamagedContainerError,
    Header,
    IntegrityError,
    NotAContainerError,
    Result,
    UnsupportedModeError,
    decrypt_file,
    encrypt_file,
    read_header,
)


PASSWORD: Final[bytes] = "пароль".encode()

# Число итераций PBKDF2 в тестах: рабочее значение сделало бы прогон долгим,
# а на проверку формата и потоковой обработки оно не влияет.
ITERATIONS: Final[int] = 2


def _source(tmp_path: Path, size: int = 2048, name: str = "исходный.bin") -> Path:
    path: Path = tmp_path / name
    path.write_bytes(os.urandom(size))
    return path


def test_round_trip_restores_the_file(tmp_path: Path) -> None:
    source: Path = _source(tmp_path)
    encrypted: Path = tmp_path / "шифр.magma"
    restored: Path = tmp_path / "обратно.bin"

    outcome: Result = encrypt_file(source, encrypted, PASSWORD, iterations=ITERATIONS)
    decrypt_file(encrypted, restored, PASSWORD)

    assert restored.read_bytes() == source.read_bytes()
    assert outcome.source_size == 2048
    assert outcome.target_size == encrypted.stat().st_size


def test_header_keeps_the_original_name(tmp_path: Path) -> None:
    source: Path = _source(tmp_path, name="таблица.xlsx")
    encrypted: Path = tmp_path / "шифр.magma"
    encrypt_file(source, encrypted, PASSWORD, iterations=ITERATIONS)

    header: Header = read_header(encrypted)
    assert header.original_name == "таблица.xlsx"
    assert header.plaintext_size == 2048
    assert header.iterations == ITERATIONS


def test_each_encryption_uses_new_salt_and_sync(tmp_path: Path) -> None:
    source: Path = _source(tmp_path)
    first: Path = tmp_path / "первый.magma"
    second: Path = tmp_path / "второй.magma"
    encrypt_file(source, first, PASSWORD, iterations=ITERATIONS)
    encrypt_file(source, second, PASSWORD, iterations=ITERATIONS)
    assert first.read_bytes() != second.read_bytes()


def test_wrong_password_is_detected(tmp_path: Path) -> None:
    source: Path = _source(tmp_path)
    encrypted: Path = tmp_path / "шифр.magma"
    restored: Path = tmp_path / "обратно.bin"
    encrypt_file(source, encrypted, PASSWORD, iterations=ITERATIONS)

    with pytest.raises(IntegrityError):
        decrypt_file(encrypted, restored, "другой".encode())
    assert not restored.exists()


def test_damaged_ciphertext_is_detected(tmp_path: Path) -> None:
    source: Path = _source(tmp_path)
    encrypted: Path = tmp_path / "шифр.magma"
    restored: Path = tmp_path / "обратно.bin"
    encrypt_file(source, encrypted, PASSWORD, iterations=ITERATIONS)

    damaged = bytearray(encrypted.read_bytes())
    damaged[-1] ^= 0x01
    encrypted.write_bytes(bytes(damaged))
    with pytest.raises(IntegrityError):
        decrypt_file(encrypted, restored, PASSWORD)
    assert not restored.exists()


def test_damaged_header_is_detected(tmp_path: Path) -> None:
    source: Path = _source(tmp_path)
    encrypted: Path = tmp_path / "шифр.magma"
    restored: Path = tmp_path / "обратно.bin"
    encrypt_file(source, encrypted, PASSWORD, iterations=ITERATIONS)

    damaged = bytearray(encrypted.read_bytes())
    # Байт номер 30 попадает в синхропосылку — заголовок остаётся разбираемым.
    damaged[30] ^= 0x01
    encrypted.write_bytes(bytes(damaged))
    with pytest.raises(IntegrityError):
        decrypt_file(encrypted, restored, PASSWORD)


def test_foreign_file_is_rejected(tmp_path: Path) -> None:
    foreign: Path = _source(tmp_path, name="чужой.bin")
    with pytest.raises(NotAContainerError):
        decrypt_file(foreign, tmp_path / "обратно.bin", PASSWORD)


def test_unknown_mode_is_rejected(tmp_path: Path) -> None:
    source: Path = _source(tmp_path)
    encrypted: Path = tmp_path / "шифр.magma"
    encrypt_file(source, encrypted, PASSWORD, iterations=ITERATIONS)
    damaged = bytearray(encrypted.read_bytes())
    damaged[8] = 0x7F
    encrypted.write_bytes(bytes(damaged))
    with pytest.raises(UnsupportedModeError):
        decrypt_file(encrypted, tmp_path / "обратно.bin", PASSWORD)


def test_truncated_header_is_rejected(tmp_path: Path) -> None:
    source: Path = _source(tmp_path)
    encrypted: Path = tmp_path / "шифр.magma"
    encrypt_file(source, encrypted, PASSWORD, iterations=ITERATIONS)
    encrypted.write_bytes(encrypted.read_bytes()[:20])
    with pytest.raises(DamagedContainerError):
        read_header(encrypted)


def test_empty_and_short_files_are_supported(tmp_path: Path) -> None:
    for size in (0, 1, 7, 8, 9):
        source: Path = _source(tmp_path, size=size, name=f"файл-{size}.bin")
        encrypted: Path = tmp_path / f"шифр-{size}.magma"
        restored: Path = tmp_path / f"обратно-{size}.bin"
        encrypt_file(source, encrypted, PASSWORD, iterations=ITERATIONS)
        decrypt_file(encrypted, restored, PASSWORD)
        assert restored.read_bytes() == source.read_bytes()


def test_progress_counts_every_byte(tmp_path: Path) -> None:
    source: Path = _source(tmp_path, size=1000)
    encrypted: Path = tmp_path / "шифр.magma"
    seen: list[int] = []
    encrypt_file(
        source,
        encrypted,
        PASSWORD,
        iterations=ITERATIONS,
        chunk_size=256,
        on_progress=seen.append,
    )
    assert seen == [256, 512, 768, 1000]

    # При расшифровании файл читается дважды, поэтому счётчик доходит до двух длин.
    ciphertext: int = 1000
    seen.clear()
    decrypt_file(
        encrypted,
        tmp_path / "обратно.bin",
        PASSWORD,
        chunk_size=256,
        on_progress=seen.append,
    )
    assert seen[-1] == ciphertext * 2


def test_cancelling_removes_the_unfinished_file(tmp_path: Path) -> None:
    source: Path = _source(tmp_path, size=4096)
    encrypted: Path = tmp_path / "шифр.magma"
    calls: list[int] = []

    def cancel_after_first_chunk() -> bool:
        calls.append(1)
        return len(calls) > 2

    with pytest.raises(CancelledError):
        encrypt_file(
            source,
            encrypted,
            PASSWORD,
            iterations=ITERATIONS,
            chunk_size=512,
            is_cancelled=cancel_after_first_chunk,
        )
    assert not encrypted.exists()
