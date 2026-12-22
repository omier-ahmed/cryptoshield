import base64

import pytest

from core import aes_module as aes
from core.errors import IntegrityError, InvalidInputError, InvalidKeyError

FAST = 100_000  # minimum allowed iterations: keeps tests quick


def test_text_round_trip():
    token, _ = aes.encrypt_text("Top secret ✓ unicode", "correct horse", FAST)
    assert aes.decrypt_text(token, "correct horse") == "Top secret ✓ unicode"


def test_default_iterations_are_at_least_600k():
    assert aes.DEFAULT_ITERATIONS >= 600_000


def test_same_plaintext_gives_different_ciphertexts():
    a, _ = aes.encrypt_text("same", "pw", FAST)
    b, _ = aes.encrypt_text("same", "pw", FAST)
    assert a != b  # random salt and nonce every time


def test_wrong_password_rejected():
    token, _ = aes.encrypt_text("hello", "right-password", FAST)
    with pytest.raises(IntegrityError):
        aes.decrypt_text(token, "wrong-password")


@pytest.mark.parametrize("offset", [aes.HEADER_LEN, -1, 10])  # ciphertext, tag, salt
def test_tampered_container_rejected(offset):
    blob, _ = aes.encrypt_bytes(b"amount=100", "pw", FAST)
    bad = bytearray(blob)
    bad[offset] ^= 0x01
    with pytest.raises(IntegrityError):
        aes.decrypt_bytes(bytes(bad), "pw")


def test_tampered_iteration_count_rejected():
    blob, _ = aes.encrypt_bytes(b"x", "pw", FAST)
    bad = bytearray(blob)
    bad[7] ^= 0x01  # changes the iteration count inside the authenticated header
    with pytest.raises(IntegrityError):
        aes.decrypt_bytes(bytes(bad), "pw")


def test_file_round_trip_binary():
    data = bytes(range(256)) * 1000
    blob, info = aes.encrypt_bytes(data, "file-pw", FAST)
    assert info.container_len == len(data) + aes.HEADER_LEN + aes.TAG_LEN
    assert aes.decrypt_bytes(blob, "file-pw") == data


def test_empty_password_rejected():
    with pytest.raises(InvalidKeyError):
        aes.encrypt_text("hello", "", FAST)


def test_empty_plaintext_rejected():
    with pytest.raises(InvalidInputError):
        aes.encrypt_text("", "pw", FAST)


def test_invalid_base64_rejected():
    with pytest.raises(InvalidInputError):
        aes.decrypt_text("this is not base64!!", "pw")


def test_bad_file_rejected():
    with pytest.raises(InvalidInputError):
        aes.decrypt_bytes(b"just some random file contents that are long enough", "pw")


def test_truncated_file_rejected():
    blob, _ = aes.encrypt_bytes(b"hello", "pw", FAST)
    with pytest.raises(InvalidInputError):
        aes.decrypt_bytes(blob[:20], "pw")


def test_too_few_iterations_rejected():
    with pytest.raises(InvalidKeyError):
        aes.encrypt_text("hi", "pw", 1000)


def test_key_derivation_is_deterministic_for_same_salt():
    salt = b"\x00" * 16
    assert aes.derive_key("pw", salt, FAST) == aes.derive_key("pw", salt, FAST)
    assert len(aes.derive_key("pw", salt, FAST)) == 32


def test_base64_token_structure():
    token, _ = aes.encrypt_text("hi", "pw", FAST)
    assert base64.b64decode(token)[:4] == aes.MAGIC
