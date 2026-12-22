import io

import pytest

from core import hashing
from core.errors import InvalidInputError, InvalidKeyError

# NIST FIPS 180-4 example vectors
NIST_SHA256 = {
    "": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "abc": "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
    "abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq":
        "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1",
}
NIST_SHA512_ABC = ("ddaf35a193617abacc417349ae20413112e6fa4e89a97ea20a9eeee64b55d39a"
                   "2192992a274fc1a836ba3c23a3feebbd454d4423643ce80e2a9ac94fa54ca49f")


@pytest.mark.parametrize("msg,digest", NIST_SHA256.items())
def test_sha256_nist_vectors(msg, digest):
    assert hashing.hash_text(msg, "SHA-256") == digest


def test_sha512_nist_vector():
    assert hashing.hash_text("abc", "SHA-512") == NIST_SHA512_ABC


def test_hmac_rfc4231_case2():
    assert hashing.hmac_text("what do ya want for nothing?", "Jefe") == \
        "5bdcc146bf60754e6a042426089575c75a003f089d2739839dec58b964ec3843"


def test_stream_hash_equals_text_hash():
    data = b"x" * (3 * 1024 * 1024 + 7)  # crosses several 1 MB chunks
    assert hashing.hash_stream(io.BytesIO(data)) == hashing.hash_bytes(data)


def test_verify_match_ignores_case_and_spaces():
    d = hashing.hash_text("abc")
    assert hashing.verify_digest(d, " " + d.upper() + " ")


def test_verify_detects_modified_message():
    expected = hashing.hash_text("Pay 100 EGP")
    assert not hashing.verify_digest(hashing.hash_text("Pay 900 EGP"), expected)


def test_verify_rejects_non_hex():
    with pytest.raises(InvalidInputError):
        hashing.verify_digest("abc", "zzzz")


def test_verify_rejects_empty():
    with pytest.raises(InvalidInputError):
        hashing.verify_digest("abc", "")


def test_avalanche_about_half_the_bits():
    diff, total = hashing.bit_difference(hashing.hash_text("Pay Omar 100"), hashing.hash_text("Pay Omar 900"))
    assert total == 256 and 0.35 < diff / total < 0.65


def test_unknown_algorithm_rejected():
    with pytest.raises(InvalidInputError):
        hashing.hash_text("x", "SHA-999")


def test_hmac_empty_key_rejected():
    with pytest.raises(InvalidKeyError):
        hashing.hmac_text("x", "")
