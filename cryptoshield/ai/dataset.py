"""Generate the labelled password dataset used to train the strength model.

There is no downloaded dataset. Each password comes from a "recipe" that
copies how real people build passwords, and each recipe has a known label:

* Weak: leaked common passwords, name + birth year, keyboard walks
  (qwerty), digits only, single dictionary words, short strings, repeats.
* Medium: word + digits + symbol, leetspeak words (p@ssw0rd style),
  two joined words, 8-10 random lowercase+digit strings.
* Strong: 12-20 random characters from all classes, 4-5 word passphrases,
  long random strings.

Run ``python -m ai.dataset`` to write ``ai/password_dataset.csv`` for inspection.
"""
from __future__ import annotations

import csv
import random
import string
from pathlib import Path

from .vocab import COMMON_PASSWORDS, KEYBOARD_ROWS, LEET, NAMES, WORDS

LABELS = ["Weak", "Medium", "Strong"]
SYMBOLS = "!@#$%^&*?_-+=."


def _rand_str(rng: random.Random, n: int, pool: str) -> str:
    return "".join(rng.choice(pool) for _ in range(n))


def _year(rng: random.Random) -> str:
    return str(rng.randint(1960, 2026))


def weak(rng: random.Random) -> str:
    r = rng.randrange(9)
    if r == 0:
        return rng.choice(COMMON_PASSWORDS)
    if r == 1:
        return rng.choice(COMMON_PASSWORDS) + str(rng.randint(0, 999))
    if r == 2:
        return rng.choice(NAMES) + rng.choice([_year(rng), str(rng.randint(1, 99))])
    if r == 3:  # keyboard walk, sometimes reversed
        row = rng.choice(KEYBOARD_ROWS)
        i = rng.randrange(0, 3)
        w = row[i:i + rng.randint(4, 10)]
        return w[::-1] if rng.random() < 0.2 else w
    if r == 4:
        return _rand_str(rng, rng.randint(4, 8), string.digits)
    if r == 5:
        return rng.choice(WORDS)
    if r == 6:
        return rng.choice(WORDS).capitalize() + rng.choice(["1", "12", "123", "!", "1!"])
    if r == 7:
        return _rand_str(rng, rng.randint(3, 6), string.ascii_letters + string.digits)
    return rng.choice("abcxyz1") * rng.randint(4, 8)


def medium(rng: random.Random) -> str:
    r = rng.randrange(5)
    if r == 0:
        return rng.choice(WORDS).capitalize() + str(rng.randint(10, 9999)) + rng.choice(SYMBOLS)
    if r == 1:
        return rng.choice(WORDS).translate(LEET) + str(rng.randint(10, 999))
    if r == 2:
        return rng.choice(WORDS) + rng.choice(WORDS).capitalize() + str(rng.randint(1, 99))
    if r == 3:
        return _rand_str(rng, rng.randint(8, 10), string.ascii_lowercase + string.digits)
    return rng.choice(NAMES).capitalize() + rng.choice(SYMBOLS) + _year(rng) + rng.choice(SYMBOLS)


def strong(rng: random.Random) -> str:
    r = rng.randrange(4)
    if r == 0:
        return _rand_str(rng, rng.randint(12, 20), string.ascii_letters + string.digits + SYMBOLS)
    if r == 1:
        sep = rng.choice("-_. ")
        words = [rng.choice(WORDS) for _ in range(rng.randint(4, 5))]
        if rng.random() < 0.5:
            words = [w.capitalize() for w in words]
        return sep.join(words) + (str(rng.randint(0, 99)) if rng.random() < 0.5 else "")
    if r == 2:
        return _rand_str(rng, rng.randint(15, 22), string.ascii_lowercase + string.digits)
    return _rand_str(rng, rng.randint(11, 14), string.ascii_letters + string.digits + SYMBOLS)


def synthesize(n_per_class: int = 3000, seed: int = 42) -> tuple[list[str], list[int]]:
    """Return (passwords, labels). A fixed seed makes training reproducible."""
    rng = random.Random(seed)
    X: list[str] = []
    y: list[int] = []
    for label, gen in enumerate((weak, medium, strong)):
        for _ in range(n_per_class):
            X.append(gen(rng))
            y.append(label)
    return X, y


def write_csv(path: Path, n_per_class: int = 3000) -> Path:
    X, y = synthesize(n_per_class)
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["password", "label"])
        w.writerows((p, LABELS[l]) for p, l in zip(X, y))
    return path


if __name__ == "__main__":
    out = write_csv(Path(__file__).resolve().parent / "password_dataset.csv")
    print(f"Wrote {out}")
