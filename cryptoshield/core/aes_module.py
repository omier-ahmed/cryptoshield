"""AES-256-GCM with a password-derived key.

Container format ("CSH1"), all integers big-endian::

    magic   4 bytes   b"CSH1"
    iters   4 bytes   PBKDF2 iteration count
    salt   16 bytes   random per encryption
    nonce  12 bytes   random per encryption (GCM IV)
    body    N bytes   ciphertext || 16-byte GCM tag

The 36-byte header is passed to GCM as Associated Data (AAD), so changing the
iteration count, salt or nonce is detected exactly like changing the
ciphertext. Text mode wraps the container in Base64.

Why these choices
* AES-256-GCM: authenticated encryption -> confidentiality + integrity.
* PBKDF2-HMAC-SHA256, 600,000 iterations: OWASP 2023 minimum for this PRF;
  slows down offline password guessing.
* Random 16-byte salt: the same password gives a different key every time,
  defeating precomputed (rainbow) tables.
* Random 96-bit nonce: GCM must never reuse a (key, nonce) pair. A fresh salt
  already gives a fresh key, and the nonce is random too.
"""
from __future__ import annotations

import base64
import binascii
import os
import struct
from dataclasses import dataclass

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from .errors import IntegrityError, InvalidInputError, InvalidKeyError

MAGIC = b"CSH1"
SALT_LEN = 16
NONCE_LEN = 12
TAG_LEN = 16
KEY_LEN = 32  # 256-bit
DEFAULT_ITERATIONS = 600_000
MIN_ITERATIONS = 100_000       # refuse weaker files (downgrade protection)
MAX_ITERATIONS = 10_000_000    # refuse absurd values (DoS protection)
HEADER_LEN = len(MAGIC) + 4 + SALT_LEN + NONCE_LEN
MAX_FILE_BYTES = 200 * 1024 * 1024  # 200 MB GUI limit


@dataclass
class SealInfo:
    """Metadata shown in the GUI to explain what was produced."""
    iterations: int
    salt_hex: str
    nonce_hex: str
    key_hex_preview: str  # first 8 bytes only - for teaching, never the full key
    plaintext_len: int
    container_len: int


def derive_key(password: str, salt: bytes, iterations: int = DEFAULT_ITERATIONS) -> bytes:
    if not isinstance(password, str) or password == "":
        raise InvalidKeyError("Password must not be empty.")
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=KEY_LEN, salt=salt, iterations=iterations)
    return kdf.derive(password.encode("utf-8"))


def encrypt_bytes(data: bytes, password: str, iterations: int = DEFAULT_ITERATIONS) -> tuple[bytes, SealInfo]:
    if not isinstance(data, (bytes, bytearray)):
        raise InvalidInputError("Data must be bytes.")
    if len(data) > MAX_FILE_BYTES:
        raise InvalidInputError("File is larger than the 200 MB limit.")
    if not (MIN_ITERATIONS <= iterations <= MAX_ITERATIONS):
        raise InvalidKeyError(f"Iterations must be between {MIN_ITERATIONS:,} and {MAX_ITERATIONS:,}.")
    salt = os.urandom(SALT_LEN)
    nonce = os.urandom(NONCE_LEN)
    key = derive_key(password, salt, iterations)
    header = MAGIC + struct.pack(">I", iterations) + salt + nonce
    body = AESGCM(key).encrypt(nonce, bytes(data), header)
    blob = header + body
    info = SealInfo(iterations, salt.hex(), nonce.hex(), key[:8].hex() + "...", len(data), len(blob))
    return blob, info


def parse_header(blob: bytes) -> tuple[int, bytes, bytes, bytes, bytes]:
    """Return (iterations, salt, nonce, header, body) or raise InvalidInputError."""
    if len(blob) < HEADER_LEN + TAG_LEN:
        raise InvalidInputError("Data is too short to be a CryptoShield container.")
    if blob[:4] != MAGIC:
        raise InvalidInputError("Not a CryptoShield container (bad magic bytes).")
    (iterations,) = struct.unpack(">I", blob[4:8])
    if not (MIN_ITERATIONS <= iterations <= MAX_ITERATIONS):
        raise InvalidInputError("Container header has an invalid iteration count (corrupted or tampered).")
    salt = blob[8:8 + SALT_LEN]
    nonce = blob[8 + SALT_LEN:HEADER_LEN]
    return iterations, salt, nonce, blob[:HEADER_LEN], blob[HEADER_LEN:]


def decrypt_bytes(blob: bytes, password: str) -> bytes:
    iterations, salt, nonce, header, body = parse_header(bytes(blob))
    key = derive_key(password, salt, iterations)
    try:
        return AESGCM(key).decrypt(nonce, body, header)
    except InvalidTag:
        # GCM cannot tell *which* problem happened - by design. Do not guess.
        raise IntegrityError(
            "Authentication failed: the password is wrong OR the data was modified. "
            "Nothing was decrypted."
        ) from None


# ---- text helpers --------------------------------------------------------
def encrypt_text(plaintext: str, password: str, iterations: int = DEFAULT_ITERATIONS) -> tuple[str, SealInfo]:
    if plaintext is None or plaintext == "":
        raise InvalidInputError("Plaintext is empty.")
    blob, info = encrypt_bytes(plaintext.encode("utf-8"), password, iterations)
    return base64.b64encode(blob).decode("ascii"), info


def decrypt_text(token: str, password: str) -> str:
    if not token or not token.strip():
        raise InvalidInputError("Ciphertext is empty.")
    try:
        blob = base64.b64decode("".join(token.split()), validate=True)
    except (binascii.Error, ValueError):
        raise InvalidInputError("Ciphertext is not valid Base64.") from None
    data = decrypt_bytes(blob, password)
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        raise InvalidInputError("Decrypted data is binary, not text. Use file mode.") from None
