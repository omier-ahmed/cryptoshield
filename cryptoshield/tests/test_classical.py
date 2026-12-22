import pytest

from core import classical
from core.errors import InvalidInputError, InvalidKeyError


# ---------- known vectors ----------
def test_caesar_known_vector():
    assert classical.caesar("Hello, World!", 3).output == "Khoor, Zruog!"


def test_caesar_wraps_around_alphabet():
    assert classical.caesar("xyz XYZ", 3).output == "abc ABC"


def test_vigenere_known_vector():
    # Classic textbook example
    assert classical.vigenere("ATTACKATDAWN", "LEMON").output == "LXFOPVEFRNHR"


def test_playfair_known_vector():
    # Widely published example: key "playfair example"
    out = classical.playfair("hide the gold in the tree stump", "playfair example").output
    assert out == "BMODZBXDNABEKUDMUIXMMOUVIF"


# ---------- round trips ----------
@pytest.mark.parametrize("shift", [1, 7, 13, 25, 29, -3])
def test_caesar_round_trip(shift):
    text = "Attack at Dawn! 123"
    enc = classical.caesar(text, shift).output
    assert classical.caesar(enc, shift, decrypt=True).output == text


def test_vigenere_round_trip_keeps_case_and_punctuation():
    text = "Meet me at 10:30, Room B-12."
    enc = classical.vigenere(text, "Shield").output
    assert classical.vigenere(enc, "Shield", decrypt=True).output == text


def test_playfair_round_trip_letters():
    enc = classical.playfair("CRYPTOGRAPHY", "SHIELD").output
    assert classical.playfair(enc, "SHIELD", decrypt=True).output == "CRYPTOGRAPHY"


def test_playfair_inserts_filler_for_double_letters():
    trace = classical.playfair("BALLOON", "KEY")
    assert any("BA LX LO ON" in s for s in trace.steps)


def test_steps_are_produced():
    assert len(classical.caesar("abc", 3).steps) >= 3


# ---------- error handling ----------
def test_caesar_non_numeric_shift():
    with pytest.raises(InvalidKeyError):
        classical.caesar("hello", "abc")


def test_caesar_zero_shift_rejected():
    with pytest.raises(InvalidKeyError):
        classical.caesar("hello", 26)


def test_empty_input_rejected():
    with pytest.raises(InvalidInputError):
        classical.vigenere("   ", "KEY")


def test_vigenere_key_without_letters():
    with pytest.raises(InvalidKeyError):
        classical.vigenere("hello", "1234!")


def test_playfair_odd_ciphertext_rejected():
    with pytest.raises(InvalidInputError):
        classical.playfair("ABC", "KEY", decrypt=True)


def test_wrong_key_does_not_recover_plaintext():
    enc = classical.vigenere("SECRETMESSAGE", "RIGHT").output
    assert classical.vigenere(enc, "WRONG", decrypt=True).output != "SECRETMESSAGE"
