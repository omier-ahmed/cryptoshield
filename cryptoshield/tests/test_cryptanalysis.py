import pytest

from core import classical
from core import cryptanalysis as ca
from core.errors import InvalidInputError

TEXT = ("It was the best of times it was the worst of times it was the age of wisdom it was the age of "
        "foolishness it was the epoch of belief it was the epoch of incredulity it was the season of light")


@pytest.mark.parametrize("shift", [3, 11, 19])
def test_caesar_bruteforce_finds_shift(shift):
    assert ca.caesar_bruteforce(classical.caesar(TEXT, shift).output)[0]["shift"] == shift


@pytest.mark.parametrize("key", ["KEY", "SHIELD", "CRYPTO"])
def test_vigenere_key_recovered(key):
    r = ca.vigenere_crack(classical.vigenere(TEXT, key).output)
    assert r["key"] == key and r["plaintext"] == TEXT


def test_english_ioc_higher_than_ciphertext():
    s_plain = ca.letters_only(TEXT)
    s_cipher = ca.letters_only(classical.vigenere(TEXT, "LONGERKEY").output)
    assert ca.index_of_coincidence(s_plain) > ca.index_of_coincidence(s_cipher)


def test_frequencies_sum_to_100():
    assert abs(sum(ca.frequencies(TEXT).values()) - 100) < 1e-6


def test_vigenere_needs_enough_text():
    with pytest.raises(InvalidInputError):
        ca.vigenere_crack("ABCDEFG")
