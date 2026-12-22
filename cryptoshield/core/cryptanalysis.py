"""Attacks on the classical ciphers - shows WHY they are insecure.

* Caesar: brute force all 25 keys, rank by chi-squared distance from English.
* Vigenere: estimate key length with the Index of Coincidence (IoC), then
  solve each column as an independent Caesar cipher.
"""
from __future__ import annotations

from collections import Counter
from string import ascii_uppercase as ALPHA

from .classical import caesar, vigenere
from .errors import InvalidInputError

# Relative letter frequencies of English text (percent), A..Z.
ENGLISH_FREQ = [8.17, 1.49, 2.78, 4.25, 12.70, 2.23, 2.02, 6.09, 6.97, 0.15, 0.77, 4.03, 2.41,
                6.75, 7.51, 1.93, 0.10, 5.99, 6.33, 9.06, 2.76, 0.98, 2.36, 0.15, 1.97, 0.07]
ENGLISH_IOC = 0.066
RANDOM_IOC = 1 / 26


def letters_only(text: str) -> str:
    return "".join(c for c in text.upper() if c in ALPHA)


def frequencies(text: str) -> dict[str, float]:
    s = letters_only(text)
    if not s:
        return {c: 0.0 for c in ALPHA}
    cnt = Counter(s)
    return {c: 100 * cnt.get(c, 0) / len(s) for c in ALPHA}


def chi_squared(text: str) -> float:
    s = letters_only(text)
    n = len(s)
    if n == 0:
        return float("inf")
    cnt = Counter(s)
    return sum((cnt.get(c, 0) - n * f / 100) ** 2 / (n * f / 100) for c, f in zip(ALPHA, ENGLISH_FREQ))


def caesar_bruteforce(ciphertext: str) -> list[dict]:
    if len(letters_only(ciphertext)) < 1:
        raise InvalidInputError("Ciphertext has no letters to analyse.")
    rows = []
    for k in range(1, 26):
        pt = caesar(ciphertext, k, decrypt=True).output
        rows.append({"shift": k, "chi_squared": round(chi_squared(pt), 1), "candidate": pt[:80]})
    return sorted(rows, key=lambda r: r["chi_squared"])


def index_of_coincidence(s: str) -> float:
    n = len(s)
    if n < 2:
        return 0.0
    return sum(v * (v - 1) for v in Counter(s).values()) / (n * (n - 1))


def vigenere_key_lengths(ciphertext: str, max_len: int = 12) -> list[dict]:
    s = letters_only(ciphertext)
    if len(s) < 20:
        raise InvalidInputError("Need at least 20 letters of ciphertext for a meaningful attack.")
    rows = []
    for L in range(1, min(max_len, len(s) // 2) + 1):
        cols = [s[i::L] for i in range(L)]
        ioc = sum(index_of_coincidence(c) for c in cols) / L
        rows.append({"key_length": L, "avg_ioc": round(ioc, 4)})
    return rows


def vigenere_crack(ciphertext: str, max_len: int = 12) -> dict:
    s = letters_only(ciphertext)
    rows = vigenere_key_lengths(ciphertext, max_len)
    # Multiples of the true length also look English-like, so choose the SMALLEST
    # length whose average IoC is close to English (>= 0.06; random text ~0.038).
    english_like = [r for r in rows if r["avg_ioc"] >= 0.06]
    L = english_like[0]["key_length"] if english_like else max(rows, key=lambda r: r["avg_ioc"])["key_length"]
    key = _reduce_period(_solve_columns(s, L))  # safety net: "KEYKEY" -> "KEY"
    plaintext = vigenere(ciphertext, key, decrypt=True).output
    return {"key_length": len(key), "key": key, "plaintext": plaintext, "ioc_table": rows}


def _solve_columns(s: str, L: int) -> str:
    """Every L-th letter was shifted by the same key letter -> solve as Caesar."""
    key = ""
    for i in range(L):
        col = s[i::L]
        best = min(range(26), key=lambda k: chi_squared(caesar(col, k, decrypt=True).output) if k
                   else chi_squared(col))
        key += ALPHA[best]
    return key


def _reduce_period(key: str) -> str:
    for d in range(1, len(key)):
        if len(key) % d == 0 and key[:d] * (len(key) // d) == key:
            return key[:d]
    return key
