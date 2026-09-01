import os
from pathlib import Path
from typing import TYPE_CHECKING, Final

import pytest

from infosec.checksums import (
    ChecksumFormatError,
    ChecksumRecord,
    NoChecksumRecordsError,
    compare,
    parse_checksums,
    render_checksums,
)
from infosec.hashing.constants import BLOCK_SIZE, PI
from infosec.hashing.digest import (
    DIGEST_SIZES,
    Streebog,
    UnsupportedDigestSizeError,
    hash_file,
    pad_block,
)
from infosec.hashing.primitives import add512, linear, lps, permute, substitute
from infosec.hashing.trace import RoundTrace, trace_first_block
from infosec.hashing.vectors import TEST_VECTORS, CheckResult, TestVector as Vector, run_self_check


if TYPE_CHECKING:
    from collections.abc import Mapping


M1: Final[bytes] = TEST_VECTORS[0].message


def _vector_id(vector: Vector) -> str:
    return vector.name


@pytest.mark.parametrize("vector", TEST_VECTORS, ids=_vector_id)
@pytest.mark.parametrize("digest_size", DIGEST_SIZES)
def test_control_examples(vector: Vector, digest_size: int) -> None:
    hasher = Streebog(vector.message, digest_size=digest_size)
    assert hasher.standard_hexdigest() == vector.standard_hex(digest_size)
    assert hasher.hexdigest() == vector.tool_hex(digest_size)


def test_self_check_passes() -> None:
    results: tuple[CheckResult, ...] = run_self_check()
    assert results
    assert all(result.passed for result in results)


def test_lps_matches_the_literal_definition() -> None:
    for _ in range(50):
        state: bytes = os.urandom(BLOCK_SIZE)
        assert lps(state) == linear(permute(substitute(state)))


def test_substitution_is_a_bijection() -> None:
    assert sorted(PI) == list(range(256))


def test_permutation_is_an_involution() -> None:
    state: bytes = os.urandom(BLOCK_SIZE)
    assert permute(permute(state)) == state


def test_addition_wraps_modulo_two_to_the_512() -> None:
    top: bytes = b"\xff" * BLOCK_SIZE
    assert add512(top, b"\x00" * (BLOCK_SIZE - 1) + b"\x01") == b"\x00" * BLOCK_SIZE


def test_padding_sets_a_single_bit_next_to_the_message() -> None:
    assert pad_block(b"") == bytes(BLOCK_SIZE - 1) + b"\x01"
    assert pad_block(b"\xab\xcd") == bytes(BLOCK_SIZE - 3) + b"\x01\xcd\xab"


def test_chunked_update_matches_one_shot() -> None:
    data: bytes = os.urandom(1500)
    hasher = Streebog(digest_size=32)
    for start in range(0, len(data), 37):
        hasher.update(data[start : start + 37])
    assert hasher.hexdigest() == Streebog(data, digest_size=32).hexdigest()


def test_copy_is_independent() -> None:
    hasher = Streebog("начало".encode(), digest_size=32)
    clone: Streebog = hasher.copy()
    hasher.update("продолжение".encode())
    assert clone.hexdigest() == Streebog("начало".encode(), digest_size=32).hexdigest()


def test_unsupported_digest_size_is_rejected() -> None:
    with pytest.raises(UnsupportedDigestSizeError):
        Streebog(digest_size=48)


def test_hash_file_matches_hashing_in_memory(tmp_path: Path) -> None:
    data: bytes = os.urandom(5000)
    path: Path = tmp_path / "payload.bin"
    path.write_bytes(data)
    digests: Mapping[int, bytes] = hash_file(path, chunk_size=128)
    for size in DIGEST_SIZES:
        assert digests[size] == Streebog(data, digest_size=size).digest()


def test_hash_file_reports_progress(tmp_path: Path) -> None:
    path: Path = tmp_path / "payload.bin"
    path.write_bytes(os.urandom(1000))
    seen: list[int] = []
    hash_file(path, (32,), chunk_size=256, on_progress=seen.append)
    assert seen == [256, 512, 768, 1000]


def test_trace_reproduces_the_example_of_the_standard() -> None:
    trace: RoundTrace = trace_first_block(M1, digest_size=64)
    steps: dict[str, str] = {
        step.label: step.value.hex() for section in trace.sections for step in section.steps
    }
    assert steps["S(h (xor) N)"] == "fc" * BLOCK_SIZE
    assert steps["LPS(h (xor) N)"] == "b383fc2eced4a574" * 8
    assert steps["X[K[1]](m)"].startswith("b2b1cd1ef7ec9242")
    assert steps["SX[K[1]](m)"].startswith("4645d95fc0beec2c")
    assert steps["PSX[K[1]](m)"].startswith("46433ed624df433e")
    assert steps["LPSX[K[1]](m)"].startswith("e60059d4d8e07580")
    assert steps["K[1] (xor) C[1]"].startswith("028ba7f4d01e7f9d")
    assert steps["g_N(h, m)"].startswith("fd102cf8812ccb1191ea34af21394f38")


def test_trace_pads_a_short_message() -> None:
    trace: RoundTrace = trace_first_block(b"\x01\x02", digest_size=32)
    assert trace.padded
    assert trace.message_length == 2


def test_checksum_file_round_trip(tmp_path: Path) -> None:
    path: Path = tmp_path / "образец.bin"
    path.write_bytes(b"x" * 2048)
    digests: Mapping[int, bytes] = hash_file(path)
    records: tuple[ChecksumRecord, ...] = parse_checksums(render_checksums(path, 2048, digests))
    assert {record.digest_size for record in records} == set(DIGEST_SIZES)
    assert all(record.filename == path.name for record in records)
    assert compare(records, digests) == {"streebog256": True, "streebog512": True}


def test_checksum_file_rejects_garbage() -> None:
    with pytest.raises(ChecksumFormatError):
        parse_checksums("не хэш и не комментарий")
    with pytest.raises(NoChecksumRecordsError):
        parse_checksums("# только комментарий\n")


def test_avalanche_effect() -> None:
    first: bytes = Streebog(b"a" * 100, digest_size=32).digest()
    second: bytes = Streebog(b"a" * 99 + b"b", digest_size=32).digest()
    differing: int = sum((x ^ y).bit_count() for x, y in zip(first, second, strict=True))
    assert 96 <= differing <= 160
