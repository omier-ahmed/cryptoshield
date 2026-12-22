"""Turn a password into a numeric feature vector the ML model can learn from.

The features are designed to capture HOW attackers guess passwords:
dictionary words, leetspeak, keyboard walks, sequences, years, repeats -
not just "has an uppercase letter".
"""
from __future__ import annotations

import math
import re
from collections import Counter

from .vocab import COMMON_PASSWORDS, KEYBOARD_ROWS, NAMES, UNLEET, WORDS

FEATURE_NAMES = [
    "length", "n_lower", "n_upper", "n_digit", "n_symbol", "n_classes",
    "pool_bits", "shannon_bits", "unique_ratio", "max_repeat_run",
    "sequence_run", "keyboard_run", "dict_word_len", "is_common",
    "has_year", "trailing_digits", "only_first_upper", "dict_coverage",
]

_DICT = {w for w in set(COMMON_PASSWORDS) | set(WORDS) | set(NAMES) if len(w) >= 4}
_COMMON = set(COMMON_PASSWORDS)
_YEAR = re.compile(r"(19[5-9]\d|20[0-4]\d)")


def _pool_size(pw: str) -> int:
    pool = 0
    if any(c.islower() for c in pw): pool += 26
    if any(c.isupper() for c in pw): pool += 26
    if any(c.isdigit() for c in pw): pool += 10
    if any(not c.isalnum() for c in pw): pool += 33
    return max(pool, 1)


def _shannon_bits(pw: str) -> float:
    n = len(pw)
    if n == 0:
        return 0.0
    h = -sum((v / n) * math.log2(v / n) for v in Counter(pw).values())
    return h * n


def _max_repeat_run(pw: str) -> int:
    best = run = 1 if pw else 0
    for a, b in zip(pw, pw[1:]):
        run = run + 1 if a == b else 1
        best = max(best, run)
    return best


def _sequence_run(pw: str) -> int:
    """Longest run like 'abcd', '4321', 'xyz' (step +1 or -1)."""
    s = pw.lower()
    best = 1 if s else 0
    for step in (1, -1):
        run = 1
        for a, b in zip(s, s[1:]):
            run = run + 1 if ord(b) - ord(a) == step and a.isalnum() and b.isalnum() else 1
            best = max(best, run)
    return best


def _keyboard_run(pw: str) -> int:
    """Longest substring (>=3) found along a keyboard row, either direction."""
    s = pw.lower()
    best = 0
    for row in KEYBOARD_ROWS:
        for r in (row, row[::-1]):
            for L in range(len(s), 2, -1):
                if L <= best:
                    break
                if any(s[i:i + L] in r for i in range(len(s) - L + 1)):
                    best = L
                    break
    return best


def normalize(pw: str) -> str:
    return pw.lower().translate(UNLEET)


def _dict_word_len(pw: str) -> int:
    """Length of the longest dictionary word hidden inside (after undoing leetspeak)."""
    s = normalize(pw)
    best = 0
    for i in range(len(s)):
        for j in range(i + 4, len(s) + 1):
            if j - i > best and s[i:j] in _DICT:
                best = j - i
    return best


def dict_segments(pw: str) -> list[str]:
    """Greedy left-to-right longest-match of dictionary words (len >= 4)."""
    s = normalize(pw)
    found, i = [], 0
    while i < len(s):
        for j in range(len(s), i + 3, -1):
            if s[i:j] in _DICT:
                found.append(s[i:j]); i = j; break
        else:
            i += 1
    return found


def is_common(pw: str) -> bool:
    core = re.sub(r"[\d!@#$%^&*._-]+$", "", normalize(pw))  # strip trailing digits/symbols
    return pw.lower() in _COMMON or normalize(pw) in _COMMON or (len(core) >= 4 and core in _COMMON)


def extract(pw: str) -> dict[str, float]:
    pw = pw or ""
    n = len(pw)
    lower = sum(c.islower() for c in pw)
    upper = sum(c.isupper() for c in pw)
    digit = sum(c.isdigit() for c in pw)
    symbol = n - lower - upper - digit
    m = re.search(r"\d+$", pw)
    segs = dict_segments(pw)
    return {
        "length": n,
        "n_lower": lower,
        "n_upper": upper,
        "n_digit": digit,
        "n_symbol": symbol,
        "n_classes": sum(x > 0 for x in (lower, upper, digit, symbol)),
        "pool_bits": n * math.log2(_pool_size(pw)) if n else 0.0,
        "shannon_bits": _shannon_bits(pw),
        "unique_ratio": len(set(pw)) / n if n else 0.0,
        "max_repeat_run": _max_repeat_run(pw),
        "sequence_run": _sequence_run(pw),
        "keyboard_run": _keyboard_run(pw),
        "dict_word_len": _dict_word_len(pw),
        "is_common": float(is_common(pw)),
        "has_year": float(bool(_YEAR.search(pw))),
        "trailing_digits": len(m.group()) if m else 0,
        "only_first_upper": float(upper == 1 and n > 0 and pw[0].isupper()),
        "dict_coverage": sum(map(len, segs)) / n if n else 0.0,
        "_dict_words": len(segs),  # helper for the estimator, not a model feature
    }


def vector(pw: str) -> list[float]:
    f = extract(pw)
    return [f[k] for k in FEATURE_NAMES]


def estimate_guess_bits(f: dict[str, float]) -> float:
    """Rough attacker-aware entropy: start from the brute-force pool size and
    subtract what predictable patterns give away. Not a precise measure."""
    if f["is_common"]:
        return 10.0  # in the first ~1,000 guesses of any wordlist
    per_char = f["pool_bits"] / f["length"] if f["length"] else 0
    covered = f["dict_coverage"] * f["length"]
    # chars inside dictionary words are worth ~14 bits PER WORD (16k-word list),
    # the remaining chars are worth a brute-force character each.
    bits = (f["length"] - covered) * per_char + f["_dict_words"] * 14
    bits = min(bits, f["shannon_bits"] * 1.6 + 4 + f["_dict_words"] * 14)
    bits -= max(0, f["keyboard_run"] - 2) * 3.5
    bits -= max(0, f["sequence_run"] - 2) * 3.5
    bits -= max(0, f["max_repeat_run"] - 1) * 3
    bits -= 6 if f["has_year"] else 0
    return max(bits, 1.0)


def crack_time_label(bits: float, guesses_per_sec: float = 1e10) -> str:
    """Offline attack on a fast hash with a GPU rig (~10 billion guesses/s)."""
    seconds = (2 ** bits) / 2 / guesses_per_sec  # on average half the space is searched
    for unit, size in (("centuries", 3.15e9), ("years", 3.15e7), ("days", 86400),
                       ("hours", 3600), ("minutes", 60), ("seconds", 1)):
        if seconds >= size:
            v = seconds / size
            return "longer than the age of the universe" if unit == "centuries" and v > 1e8 else f"~{v:,.0f} {unit}"
    return "instantly"


def suggestions(pw: str, f: dict[str, float]) -> list[str]:
    tips = []
    if f["is_common"]:
        tips.append("This is (or is built on) a well-known leaked password. Attackers try it first.")
    if f["length"] < 12:
        tips.append("Make it at least 12-14 characters; length matters more than complexity.")
    if f["n_classes"] < 3:
        tips.append("Mix character types (upper, lower, digits, symbols).")
    if f["dict_word_len"] >= 4:
        tips.append("It contains a dictionary word or name; leetspeak like '@' for 'a' does not hide it.")
    if f["keyboard_run"] >= 4:
        tips.append("Avoid keyboard walks like 'qwerty' or 'asdf'.")
    if f["sequence_run"] >= 3:
        tips.append("Avoid sequences like 'abc' or '123'.")
    if f["has_year"]:
        tips.append("Years (birth year, current year) are among the first things attackers append.")
    if f["max_repeat_run"] >= 3:
        tips.append("Avoid repeating the same character.")
    if f["only_first_upper"] and f["trailing_digits"]:
        tips.append("'Capital first + digits at the end' is the most predictable pattern there is.")
    if not tips:
        tips.append("Looks good. Store it in a password manager and enable MFA where possible.")
    return tips
