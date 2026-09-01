import os
from pathlib import Path
from typing import Final

import pytest

from infosec.hashing.digest import Streebog
from infosec.magma.cfb import CipherFeedback, InvalidSyncSizeError, decrypt, encrypt
from infosec.magma.cipher import (
    InvalidBlockSizeError,
    InvalidKeySizeError,
    Magma,
    add32,
    g,
    rotate,
    round_keys,
    substitute,
)
from infosec.magma.constants import BLOCK_SIZE, KEY_SIZE, PI, ROUNDS
from infosec.magma.kdf import Hmac, derive_keys, pbkdf2, read_passphrase
from infosec.magma.mac import Imita, InvalidMacSizeError, mac
from infosec.magma.trace import trace_cycle
from infosec.magma.vectors import (
    DEMO_KEY,
    DEMO_PLAINTEXT,
    DEMO_SYNC,
    TEST_VECTORS,
    TestVector as Vector,
    run_self_check,
)


PLAIN_BLOCK: Final[bytes] = bytes.fromhex("fedcba9876543210")
CIPHER_BLOCK: Final[bytes] = bytes.fromhex("4ee901e5c2d8ca3d")


def _vector_id(vector: Vector) -> str:
    return vector.name


@pytest.mark.parametrize("vector", TEST_VECTORS, ids=_vector_id)
def test_control_examples(vector: Vector) -> None:
    assert vector.compute() == vector.expected


def test_self_check_passes() -> None:
    results = run_self_check()
    assert results
    assert all(result.passed for result in results)


def test_block_encryption_matches_the_standard() -> None:
    cipher = Magma(DEMO_KEY)
    assert cipher.encrypt_block(PLAIN_BLOCK) == CIPHER_BLOCK
    assert cipher.decrypt_block(CIPHER_BLOCK) == PLAIN_BLOCK


def test_round_keys_repeat_three_times_and_reverse() -> None:
    keys = round_keys(DEMO_KEY)
    assert len(keys) == ROUNDS
    assert keys[:8] == keys[8:16] == keys[16:24]
    assert keys[24:] == tuple(reversed(keys[:8]))
    assert keys[0] == 0xFFEEDDCC


def test_fast_round_function_matches_the_literal_definition() -> None:
    for _ in range(100):
        half = int.from_bytes(os.urandom(4), "big")
        key = int.from_bytes(os.urandom(4), "big")
        assert g(key, half) == rotate(substitute(add32(half, key)))


def test_substitution_rows_are_bijections() -> None:
    for row in PI:
        assert sorted(row) == list(range(16))


def test_block_round_trip() -> None:
    for _ in range(50):
        cipher = Magma(os.urandom(KEY_SIZE))
        block = os.urandom(BLOCK_SIZE)
        assert cipher.decrypt_block(cipher.encrypt_block(block)) == block


def test_wrong_sizes_are_rejected() -> None:
    with pytest.raises(InvalidKeySizeError):
        Magma(bytes(KEY_SIZE - 1))
    with pytest.raises(InvalidBlockSizeError):
        Magma(bytes(KEY_SIZE)).encrypt_block(bytes(BLOCK_SIZE + 1))
    with pytest.raises(InvalidSyncSizeError):
        CipherFeedback(bytes(KEY_SIZE), bytes(BLOCK_SIZE - 1))
    with pytest.raises(InvalidSyncSizeError):
        CipherFeedback(bytes(KEY_SIZE), b"")


def test_feedback_round_trip_on_arbitrary_length() -> None:
    key = os.urandom(KEY_SIZE)
    sync = os.urandom(BLOCK_SIZE)
    for length in (1, 7, 8, 9, 63, 64, 1000):
        data = os.urandom(length)
        assert decrypt(key, sync, encrypt(key, sync, data)) == data


def test_partial_last_block_shortens_the_gamma() -> None:
    """Неполный хвост шифруется той же гаммой, что и начало полного блока."""
    key = os.urandom(KEY_SIZE)
    sync = os.urandom(BLOCK_SIZE)
    data = os.urandom(BLOCK_SIZE + 3)
    assert encrypt(key, sync, data)[:-3] == encrypt(key, sync, data[:BLOCK_SIZE])


def test_chunked_processing_matches_one_shot() -> None:
    key = os.urandom(KEY_SIZE)
    sync = os.urandom(BLOCK_SIZE)
    data = os.urandom(500)
    for step in (1, 3, 8, 64):
        cipher = CipherFeedback(key, sync)
        parts = [cipher.update(data[start : start + step]) for start in range(0, len(data), step)]
        assert b"".join(parts) + cipher.finalize() == encrypt(key, sync, data)


def test_feedback_depends_on_the_ciphertext() -> None:
    """Изменение блока шифртекста портит расшифрование только двух блоков."""
    key = os.urandom(KEY_SIZE)
    sync = os.urandom(BLOCK_SIZE)
    data = bytes(4 * BLOCK_SIZE)
    damaged = bytearray(encrypt(key, sync, data))
    damaged[0] ^= 0xFF
    restored = decrypt(key, sync, bytes(damaged))
    assert restored[BLOCK_SIZE * 2 :] == data[BLOCK_SIZE * 2 :]
    assert restored[:BLOCK_SIZE] != data[:BLOCK_SIZE]


def test_mac_matches_the_standard() -> None:
    assert mac(DEMO_KEY, DEMO_PLAINTEXT, 4).hex() == "154e7210"


def test_mac_distinguishes_padding() -> None:
    """Неполный блок складывается с другим вспомогательным ключом, чем полный."""
    key = os.urandom(KEY_SIZE)
    padded = bytes(BLOCK_SIZE - 1) + b"\x80"
    assert mac(key, bytes(BLOCK_SIZE - 1)) != mac(key, padded)


def test_mac_accepts_data_in_pieces() -> None:
    key = os.urandom(KEY_SIZE)
    data = os.urandom(100)
    imita = Imita(key)
    for start in range(0, len(data), 7):
        imita.update(data[start : start + 7])
    assert imita.digest() == mac(key, data)


def test_mac_size_is_checked() -> None:
    with pytest.raises(InvalidMacSizeError):
        mac(bytes(KEY_SIZE), b"", BLOCK_SIZE + 1)


def test_pbkdf2_output_is_longer_than_one_block() -> None:
    """Длинный вывод собирается из нескольких блоков, первый совпадает с коротким."""
    short = pbkdf2(b"secret", b"salt", 2, 64)
    long = pbkdf2(b"secret", b"salt", 2, 96)
    assert long[:64] == short
    assert len(long) == 96


def test_derive_keys_splits_the_output() -> None:
    material = pbkdf2(b"secret", bytes(16), 2, KEY_SIZE * 2)
    cipher_key, mac_key = derive_keys(b"secret", bytes(16), 2)
    assert cipher_key != mac_key
    assert cipher_key + mac_key == material


def test_hmac_hashes_a_long_key() -> None:
    """Ключ длиннее блока хэш-функции заменяется своим хэшем."""
    key = os.urandom(200)
    folded = Streebog(key, digest_size=64).digest()
    assert Hmac(key).compute(b"data") == Hmac(folded).compute(b"data")


def test_read_passphrase_drops_one_line_ending(tmp_path: Path) -> None:
    path = tmp_path / "пароль.txt"
    path.write_bytes("пароль\r\n".encode())
    assert read_passphrase(path) == "пароль".encode()
    path.write_bytes("пароль\n\n".encode())
    assert read_passphrase(path) == "пароль\n".encode()


def test_trace_reproduces_the_mode() -> None:
    trace = trace_cycle(DEMO_KEY, DEMO_SYNC, DEMO_PLAINTEXT[:BLOCK_SIZE], "контрольный пример")
    steps = {step.label: step.value for section in trace.sections for step in section.steps}
    assert steps["C1 = P1 (xor) Г1"] == encrypt(DEMO_KEY, DEMO_SYNC, DEMO_PLAINTEXT[:8]).hex()
    assert steps["Г1 = E_K(MSB_n(R1))"] == Magma(DEMO_KEY).encrypt_block(DEMO_SYNC).hex()
    assert steps["a0 [+] K1"] == "909aabbb"
    assert steps["раунд 32"].split()[1] == steps["раунд 31"].split()[1]


def test_trace_covers_every_round() -> None:
    trace = trace_cycle(DEMO_KEY, DEMO_SYNC, DEMO_PLAINTEXT[:BLOCK_SIZE], "контрольный пример")
    rounds = next(section for section in trace.sections if section.title.startswith("Раунды"))
    labels = [step.label for step in rounds.steps]
    assert labels == [f"раунд {number}" for number in range(2, ROUNDS + 1)]
