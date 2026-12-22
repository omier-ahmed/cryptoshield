"""RSA public-key cryptography: key generation, OAEP encryption, PSS signatures.

* Encryption uses RSA-OAEP with SHA-256 (never "textbook" RSA or PKCS#1 v1.5).
* Signatures use RSA-PSS with SHA-256 and maximum salt length.
* Hybrid mode wraps a random AES-256-GCM key with RSA-OAEP so messages of any
  length can be encrypted - this is how real systems (TLS, PGP) use RSA.

OAEP maximum plaintext = k - 2*hLen - 2 bytes, where k = key size in bytes and
hLen = 32 for SHA-256. For 2048-bit keys that is 256 - 64 - 2 = 190 bytes.
"""
from __future__ import annotations

import base64
import binascii
import json
import os
from dataclasses import dataclass

from cryptography.exceptions import InvalidSignature, InvalidTag
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from .errors import IntegrityError, InvalidInputError, InvalidKeyError

ALLOWED_SIZES = (2048, 3072, 4096)
_OAEP = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
_PSS = padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH)


@dataclass
class KeyPairPEM:
    private_pem: str
    public_pem: str
    bits: int


def oaep_max_bytes(bits: int) -> int:
    return bits // 8 - 2 * 32 - 2


def generate_keypair(bits: int = 2048, passphrase: str | None = None) -> KeyPairPEM:
    if bits not in ALLOWED_SIZES:
        raise InvalidKeyError(f"Key size must be one of {ALLOWED_SIZES}.")
    key = rsa.generate_private_key(public_exponent=65537, key_size=bits)
    enc = (serialization.BestAvailableEncryption(passphrase.encode())
           if passphrase else serialization.NoEncryption())
    priv = key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, enc)
    pub = key.public_key().public_bytes(serialization.Encoding.PEM,
                                        serialization.PublicFormat.SubjectPublicKeyInfo)
    return KeyPairPEM(priv.decode(), pub.decode(), bits)


def load_public(pem: str) -> rsa.RSAPublicKey:
    if not pem or "BEGIN PUBLIC KEY" not in pem:
        raise InvalidKeyError("Paste a PEM public key (-----BEGIN PUBLIC KEY-----).")
    try:
        key = serialization.load_pem_public_key(pem.strip().encode())
    except (ValueError, TypeError):
        raise InvalidKeyError("Public key PEM is malformed.") from None
    if not isinstance(key, rsa.RSAPublicKey):
        raise InvalidKeyError("This is not an RSA public key.")
    return key


def load_private(pem: str, passphrase: str | None = None) -> rsa.RSAPrivateKey:
    if not pem or "PRIVATE KEY" not in pem:
        raise InvalidKeyError("Paste a PEM private key (-----BEGIN ... PRIVATE KEY-----).")
    try:
        key = serialization.load_pem_private_key(
            pem.strip().encode(), password=passphrase.encode() if passphrase else None)
    except TypeError:
        raise InvalidKeyError("This private key is passphrase-protected: enter the passphrase "
                              "(or a passphrase was given for an unprotected key).") from None
    except ValueError:
        raise InvalidKeyError("Private key is malformed or the passphrase is wrong.") from None
    if not isinstance(key, rsa.RSAPrivateKey):
        raise InvalidKeyError("This is not an RSA private key.")
    return key


def key_details(public_pem: str) -> dict:
    nums = load_public(public_pem).public_numbers()
    n_hex = format(nums.n, "x")
    return {"bits": nums.n.bit_length(), "e": nums.e,
            "n (modulus, hex preview)": n_hex[:32] + "..." + n_hex[-16:],
            "OAEP max plaintext (bytes)": oaep_max_bytes(nums.n.bit_length())}


def _b64d(s: str, what: str) -> bytes:
    try:
        return base64.b64decode("".join((s or "").split()), validate=True)
    except (binascii.Error, ValueError):
        raise InvalidInputError(f"{what} is not valid Base64.") from None


# ---- OAEP ----------------------------------------------------------------
def encrypt(message: str, public_pem: str) -> str:
    if not message:
        raise InvalidInputError("Message is empty.")
    key = load_public(public_pem)
    data = message.encode("utf-8")
    limit = oaep_max_bytes(key.key_size)
    if len(data) > limit:
        raise InvalidInputError(f"Message is {len(data)} bytes but RSA-OAEP with a {key.key_size}-bit key "
                                f"can only encrypt {limit} bytes. Use Hybrid mode for long messages.")
    return base64.b64encode(key.encrypt(data, _OAEP)).decode()


def decrypt(ciphertext_b64: str, private_pem: str, passphrase: str | None = None) -> str:
    key = load_private(private_pem, passphrase)
    ct = _b64d(ciphertext_b64, "Ciphertext")
    if len(ct) != key.key_size // 8:
        raise InvalidInputError("Ciphertext length does not match this key size (wrong key or corrupted data).")
    try:
        return key.decrypt(ct, _OAEP).decode("utf-8")
    except ValueError:
        raise IntegrityError("Decryption failed: wrong private key or the ciphertext was modified.") from None


# ---- Hybrid RSA + AES-GCM -----------------------------------------------
def hybrid_encrypt(message: str, public_pem: str) -> str:
    if not message:
        raise InvalidInputError("Message is empty.")
    key = load_public(public_pem)
    session = AESGCM.generate_key(bit_length=256)
    nonce = os.urandom(12)
    body = AESGCM(session).encrypt(nonce, message.encode("utf-8"), None)
    pkg = {"v": 1, "alg": "RSA-OAEP-SHA256+AES-256-GCM",
           "ek": base64.b64encode(key.encrypt(session, _OAEP)).decode(),
           "n": base64.b64encode(nonce).decode(),
           "ct": base64.b64encode(body).decode()}
    return base64.b64encode(json.dumps(pkg).encode()).decode()


def hybrid_decrypt(package_b64: str, private_pem: str, passphrase: str | None = None) -> str:
    key = load_private(private_pem, passphrase)
    try:
        pkg = json.loads(_b64d(package_b64, "Package"))
        ek, nonce, ct = (base64.b64decode(pkg[f]) for f in ("ek", "n", "ct"))
    except (ValueError, KeyError, TypeError, binascii.Error):
        raise InvalidInputError("Hybrid package is malformed.") from None
    try:
        session = key.decrypt(ek, _OAEP)
        return AESGCM(session).decrypt(nonce, ct, None).decode("utf-8")
    except (ValueError, InvalidTag):
        raise IntegrityError("Decryption failed: wrong private key or the package was modified.") from None


# ---- PSS signatures -----------------------------------------------------
def sign(message: str, private_pem: str, passphrase: str | None = None) -> str:
    if message is None or message == "":
        raise InvalidInputError("Message is empty.")
    key = load_private(private_pem, passphrase)
    return base64.b64encode(key.sign(message.encode("utf-8"), _PSS, hashes.SHA256())).decode()


def verify(message: str, signature_b64: str, public_pem: str) -> bool:
    """True if valid; False if the message/signature/key do not match."""
    key = load_public(public_pem)
    sig = _b64d(signature_b64, "Signature")
    try:
        key.verify(sig, (message or "").encode("utf-8"), _PSS, hashes.SHA256())
        return True
    except InvalidSignature:
        return False
