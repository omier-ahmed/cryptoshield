"""Performance measurements for the Performance page.

Every algorithm is timed on the same inputs (1 KB, 100 KB, 1 MB) so the
results can be compared fairly. We report the MEDIAN of several runs because
the median ignores one-off spikes (e.g. the OS scheduling another process).

RSA cannot encrypt 1 MB directly (OAEP limit is 190 bytes for 2048-bit), so
for RSA we time the hybrid scheme real systems use: RSA-OAEP wraps a random
AES key, and AES-GCM encrypts the data.
"""
from __future__ import annotations

import os
import statistics
import time
from typing import Callable

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from . import aes_module, classical, hashing

SIZES = {"1 KB": 1024, "100 KB": 100 * 1024, "1 MB": 1024 * 1024}
_OAEP = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
_PSS = padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH)


def timeit(fn: Callable[[], object], repeat: int = 5) -> float:
    """Median wall-clock time in milliseconds."""
    samples = []
    for _ in range(max(1, repeat)):
        t0 = time.perf_counter()
        fn()
        samples.append((time.perf_counter() - t0) * 1000)
    return statistics.median(samples)


def _row(algorithm: str, label: str, size: int, ms: float) -> dict:
    return {"algorithm": algorithm, "input": label, "bytes": size, "ms": round(ms, 3),
            "MB/s": round((size / 1_048_576) / (ms / 1000), 2) if ms > 0 else float("inf")}


def bench_all(sizes: dict[str, int] | None = None, repeat: int = 3,
              progress: Callable[[float, str], None] | None = None) -> list[dict]:
    """Time every algorithm on every input size. `progress(fraction, text)` is optional."""
    sizes = sizes or SIZES
    aes_key, nonce = AESGCM.generate_key(256), os.urandom(12)
    aes = AESGCM(aes_key)
    rsa_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    rsa_pub = rsa_key.public_key()

    def rsa_hybrid(data: bytes) -> None:
        session = AESGCM.generate_key(256)
        rsa_pub.encrypt(session, _OAEP)
        AESGCM(session).encrypt(nonce, data, None)

    jobs: list[tuple[str, Callable[[bytes, str], Callable[[], object]], bool]] = [
        ("AES-256-GCM encrypt", lambda d, t: (lambda: aes.encrypt(nonce, d, None)), False),
        ("RSA-2048 hybrid encrypt", lambda d, t: (lambda: rsa_hybrid(d)), False),
        ("RSA-2048 PSS sign", lambda d, t: (lambda: rsa_key.sign(d, _PSS, hashes.SHA256())), False),
        ("SHA-256", lambda d, t: (lambda: hashing.hash_bytes(d, "SHA-256")), False),
        ("SHA-512", lambda d, t: (lambda: hashing.hash_bytes(d, "SHA-512")), False),
        ("Caesar (pure Python)", lambda d, t: (lambda: classical.caesar(t, 3)), True),
        ("Vigenere (pure Python)", lambda d, t: (lambda: classical.vigenere(t, "SHIELD")), True),
        ("Playfair (pure Python)", lambda d, t: (lambda: classical.playfair(t, "SHIELD")), True),
    ]
    rows, total, done = [], len(jobs) * len(sizes), 0
    for label, size in sizes.items():
        data = os.urandom(size)
        text = ("the quick brown fox jumps over the lazy dog " * (size // 44 + 1))[:size]
        for name, make, slow in jobs:
            reps = 1 if (slow and size >= 100 * 1024) else repeat  # keep pure-Python runs short
            rows.append(_row(name, label, size, timeit(make(data, text), reps)))
            done += 1
            if progress:
                progress(done / total, f"{name} on {label}")
    return rows


def bench_pbkdf2(iterations: tuple[int, ...] = (100_000, 300_000, 600_000, 1_000_000)) -> list[dict]:
    """Shows the deliberate cost of key derivation: each guess costs the attacker this much too."""
    salt = os.urandom(16)
    return [{"iterations": it, "ms": round(timeit(lambda i=it: aes_module.derive_key("bench", salt, i), 1), 1)}
            for it in iterations]


def bench_rsa_ops(repeat: int = 3) -> list[dict]:
    t0 = time.perf_counter()
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    keygen = (time.perf_counter() - t0) * 1000
    pub, msg = key.public_key(), b"benchmark message"
    ct, sig = pub.encrypt(msg, _OAEP), key.sign(msg, _PSS, hashes.SHA256())
    ops = {
        "Key generation (1 run)": keygen,
        "OAEP encrypt (public key)": timeit(lambda: pub.encrypt(msg, _OAEP), repeat),
        "OAEP decrypt (private key)": timeit(lambda: key.decrypt(ct, _OAEP), repeat),
        "PSS sign (private key)": timeit(lambda: key.sign(msg, _PSS, hashes.SHA256()), repeat),
        "PSS verify (public key)": timeit(lambda: pub.verify(sig, msg, _PSS, hashes.SHA256()), repeat),
    }
    return [{"operation": k, "ms": round(v, 3)} for k, v in ops.items()]
