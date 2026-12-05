"""Small, auditable CPython-compatible MT19937 integer-seed reference.

This is a reference implementation for validating third-party claims about
Python random.Random(seed).getrandbits(k). It is not a puzzle solver, seed
searcher, or performance implementation.
"""
from __future__ import annotations

_MASK32 = 0xFFFFFFFF
_N = 624


def _seed_words(seed: int) -> list[int]:
    if not isinstance(seed, int):
        raise TypeError("seed must be an int")
    value = abs(seed)
    words: list[int] = []
    while value:
        words.append(value & _MASK32)
        value >>= 32
    return words or [0]


def _initialize(seed: int) -> list[int]:
    key = _seed_words(seed)
    state = [0] * _N
    state[0] = 19650218
    for i in range(1, _N):
        state[i] = (
            1812433253 * (state[i - 1] ^ (state[i - 1] >> 30)) + i
        ) & _MASK32

    i, j = 1, 0
    for _ in range(max(_N, len(key))):
        state[i] = (
            (state[i] ^ ((state[i - 1] ^ (state[i - 1] >> 30)) * 1664525))
            + key[j]
            + j
        ) & _MASK32
        i += 1
        j += 1
        if i >= _N:
            state[0] = state[_N - 1]
            i = 1
        if j >= len(key):
            j = 0

    for _ in range(_N - 1):
        state[i] = (
            (state[i] ^ ((state[i - 1] ^ (state[i - 1] >> 30)) * 1566083941))
            - i
        ) & _MASK32
        i += 1
        if i >= _N:
            state[0] = state[_N - 1]
            i = 1

    state[0] = 0x80000000
    return state


class CPythonMT19937:
    """MT19937 matching CPython integer seeding and getrandbits word order."""

    def __init__(self, seed: int):
        self._state = _initialize(seed)
        self._index = _N

    def _next_uint32(self) -> int:
        state = self._state
        if self._index >= _N:
            for i in range(_N):
                y = (state[i] & 0x80000000) | (
                    state[(i + 1) % _N] & 0x7FFFFFFF
                )
                state[i] = (
                    state[(i + 397) % _N]
                    ^ (y >> 1)
                    ^ (0x9908B0DF if y & 1 else 0)
                )
            self._index = 0

        y = state[self._index]
        self._index += 1
        y ^= y >> 11
        y ^= (y << 7) & 0x9D2C5680
        y ^= (y << 15) & 0xEFC60000
        y ^= y >> 18
        return y & _MASK32

    def getrandbits(self, k: int) -> int:
        """Return k random bits, with CPython's little-word-first assembly."""
        if not isinstance(k, int):
            raise TypeError("number of bits must be an integer")
        if k < 0:
            raise ValueError("number of bits must be non-negative")
        if k == 0:
            return 0
        if k <= 32:
            return self._next_uint32() >> (32 - k)

        words = (k - 1) // 32 + 1
        result = 0
        for i in range(words):
            word = self._next_uint32()
            if i == words - 1 and (k & 31):
                word >>= 32 - (k & 31)
            result |= word << (32 * i)
        return result
