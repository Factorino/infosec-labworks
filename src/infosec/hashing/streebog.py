"""Раундовые функции стандарта (раздел 8): развёртывание ключей, E и g_N."""

from infosec.hashing.constants import ITERATION_CONSTANTS
from infosec.hashing.primitives import lps, xor512


def key_schedule(key: bytes) -> tuple[bytes, ...]:
    """Итерационные ключи K[1]..K[13]: K[i] = LPS(K[i-1] (xor) C[i-1]).

    В кортеже они лежат с индексами 0..12, то есть K[i] стандарта — это
    ``keys[i - 1]``.
    """
    keys: list[bytes] = [key]
    for constant in ITERATION_CONSTANTS:
        keys.append(lps(xor512(keys[-1], constant)))
    return tuple(keys)


def encrypt(key: bytes, block: bytes) -> bytes:
    """E(K, m) = X[K[13]] LPS X[K[12]] ... LPS X[K[2]] LPS X[K[1]](m)."""
    keys = key_schedule(key)
    state = xor512(keys[0], block)
    for round_key in keys[1:]:
        state = xor512(lps(state), round_key)
    return state


def compress(state: bytes, counter: bytes, block: bytes) -> bytes:
    """g_N(h, m) = E(LPS(h (xor) N), m) (xor) h (xor) m."""
    key = lps(xor512(state, counter))
    return xor512(xor512(encrypt(key, block), state), block)
