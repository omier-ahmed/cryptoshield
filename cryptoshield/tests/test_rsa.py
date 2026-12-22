import base64

import pytest

from core import rsa_module as rsa
from core.errors import IntegrityError, InvalidInputError, InvalidKeyError


def test_keypair_is_2048_bits(keypair):
    d = rsa.key_details(keypair.public_pem)
    assert d["bits"] == 2048 and d["e"] == 65537


def test_oaep_round_trip(keypair):
    ct = rsa.encrypt("Meet at gate 3", keypair.public_pem)
    assert rsa.decrypt(ct, keypair.private_pem) == "Meet at gate 3"


def test_oaep_is_randomized(keypair):
    assert rsa.encrypt("same", keypair.public_pem) != rsa.encrypt("same", keypair.public_pem)


def test_oaep_message_too_long(keypair):
    with pytest.raises(InvalidInputError):
        rsa.encrypt("x" * 191, keypair.public_pem)  # limit is 190 bytes


def test_oaep_max_length_allowed(keypair):
    msg = "y" * rsa.oaep_max_bytes(2048)
    assert rsa.decrypt(rsa.encrypt(msg, keypair.public_pem), keypair.private_pem) == msg


def test_decrypt_with_wrong_private_key(keypair):
    other = rsa.generate_keypair(2048)
    ct = rsa.encrypt("secret", keypair.public_pem)
    with pytest.raises(IntegrityError):
        rsa.decrypt(ct, other.private_pem)


def test_tampered_rsa_ciphertext(keypair):
    raw = bytearray(base64.b64decode(rsa.encrypt("secret", keypair.public_pem)))
    raw[5] ^= 0xFF
    with pytest.raises(IntegrityError):
        rsa.decrypt(base64.b64encode(raw).decode(), keypair.private_pem)


def test_hybrid_round_trip_long_message(keypair):
    msg = "Long report. " * 500
    pkg = rsa.hybrid_encrypt(msg, keypair.public_pem)
    assert rsa.hybrid_decrypt(pkg, keypair.private_pem) == msg


def test_sign_verify_valid(keypair):
    sig = rsa.sign("approve invoice 1042", keypair.private_pem)
    assert rsa.verify("approve invoice 1042", sig, keypair.public_pem) is True


def test_verify_fails_on_modified_message(keypair):
    sig = rsa.sign("Pay 100 EGP", keypair.private_pem)
    assert rsa.verify("Pay 900 EGP", sig, keypair.public_pem) is False


def test_verify_fails_with_other_public_key(keypair):
    other = rsa.generate_keypair(2048)
    sig = rsa.sign("hello", keypair.private_pem)
    assert rsa.verify("hello", sig, other.public_pem) is False


def test_invalid_public_key_rejected():
    with pytest.raises(InvalidKeyError):
        rsa.encrypt("hi", "-----BEGIN PUBLIC KEY-----\nnot a key\n-----END PUBLIC KEY-----")


def test_missing_key_rejected():
    with pytest.raises(InvalidKeyError):
        rsa.encrypt("hi", "")


def test_passphrase_protected_key(protected_keypair):
    ct = rsa.encrypt("hi", protected_keypair.public_pem)
    assert rsa.decrypt(ct, protected_keypair.private_pem, "s3cret-pass") == "hi"
    with pytest.raises(InvalidKeyError):
        rsa.decrypt(ct, protected_keypair.private_pem, "wrong-pass")
    with pytest.raises(InvalidKeyError):
        rsa.decrypt(ct, protected_keypair.private_pem)  # passphrase missing


def test_invalid_key_size_rejected():
    with pytest.raises(InvalidKeyError):
        rsa.generate_keypair(1024)


def test_invalid_signature_base64(keypair):
    with pytest.raises(InvalidInputError):
        rsa.verify("hi", "%%%not-base64%%%", keypair.public_pem)
