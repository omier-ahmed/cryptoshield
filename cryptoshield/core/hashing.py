"""Hashing, HMAC and verification using Python's standard ``hashlib``/``hmac``."""
from __future__ import annotations

import hashlib
import hmac
from typing import BinaryIO

from .errors import InvalidInputError, InvalidKeyError

# name -> (constructor, security note)
ALGORITHMS: dict[str, tuple] = {
    "SHA-256": (hashlib.sha256, "Secure. SHA-2 family, 256-bit output. Industry default."),
    "SHA-512": (hashlib.sha512, "Secure. 512-bit output, often faster than SHA-256 on 64-bit CPUs."),
    "SHA3-256": (hashlib.sha3_256, "Secure. Keccak sponge design, unrelated to SHA-2 internals."),
    "BLAKE2b": (hashlib.blake2b, "Secure and very fast. 512-bit output."),
    "SHA-1": (hashlib.sha1, "BROKEN for collisions (SHAttered, 2017). Do not use for security."),
    "MD5": (hashlib.md5, "BROKEN. Collisions in seconds. Shown only for comparison."),
}
INSECURE = {"MD5", "SHA-1"}


def _ctor(name: str):
    if name not in ALGORITHMS:
        raise InvalidInputError(f"Unknown algorithm '{name}'.")
    return ALGORITHMS[name][0]


def hash_text(text: str, algorithm: str = "SHA-256") -> str:
    if text is None:
        raise InvalidInputError("No text supplied.")
    return _ctor(algorithm)(text.encode("utf-8")).hexdigest()


def hash_bytes(data: bytes, algorithm: str = "SHA-256") -> str:
    return _ctor(algorithm)(data).hexdigest()


def hash_stream(fp: BinaryIO, algorithm: str = "SHA-256", chunk: int = 1 << 20) -> str:
    """Hash a file in 1 MB chunks so large files do not fill memory."""
    h = _ctor(algorithm)()
    for block in iter(lambda: fp.read(chunk), b""):
        h.update(block)
    return h.hexdigest()


def hmac_text(text: str, key: str) -> str:
    if not key:
        raise InvalidKeyError("HMAC key must not be empty.")
    return hmac.new(key.encode("utf-8"), (text or "").encode("utf-8"), hashlib.sha256).hexdigest()


def normalize_digest(d: str) -> str:
    return "".join((d or "").split()).lower()


def verify_digest(computed: str, expected: str) -> bool:
    """Constant-time comparison so timing does not leak how many chars matched."""
    exp = normalize_digest(expected)
    if not exp:
        raise InvalidInputError("Expected hash is empty.")
    if any(c not in "0123456789abcdef" for c in exp):
        raise InvalidInputError("Expected hash must be hexadecimal (0-9, a-f).")
    return hmac.compare_digest(normalize_digest(computed), exp)


def bit_difference(hex_a: str, hex_b: str) -> tuple[int, int]:
    """Return (differing bits, total bits) - used for the avalanche demo."""
    a, b = bytes.fromhex(hex_a), bytes.fromhex(hex_b)
    diff = sum(bin(x ^ y).count("1") for x, y in zip(a, b))
    return diff, len(a) * 8
