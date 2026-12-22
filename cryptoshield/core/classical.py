"""Classical ciphers implemented by hand (no crypto libraries).

Each public function returns a :class:`Trace` holding the output text plus a
list of human-readable steps, so the GUI can teach *what happened* and not
just show the result.

These ciphers are for education only. All of them are broken by simple
cryptanalysis (see ``core.cryptanalysis``).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from string import ascii_uppercase as ALPHA

from .errors import InvalidInputError, InvalidKeyError

MAX_TRACE_LINES = 60  # keep the step log readable for long messages


@dataclass
class Trace:
    output: str
    steps: list[str] = field(default_factory=list)
    table: list[dict] = field(default_factory=list)  # per-character mapping rows

    def log(self, line: str) -> None:
        self.steps.append(line)


def _require_text(text: str) -> None:
    if text is None or not str(text).strip():
        raise InvalidInputError("Input text is empty.")


def _shift_letter(ch: str, shift: int) -> str:
    """Shift one letter, keeping its case. Non-letters are returned unchanged."""
    if not ch.isascii() or not ch.isalpha():
        return ch
    base = ord("A") if ch.isupper() else ord("a")
    return chr((ord(ch) - base + shift) % 26 + base)


# --------------------------------------------------------------------------
# Caesar
# --------------------------------------------------------------------------
def caesar(text: str, shift: int, decrypt: bool = False) -> Trace:
    """Caesar cipher: C = (P + k) mod 26, P = (C - k) mod 26."""
    _require_text(text)
    try:
        shift = int(shift)
    except (TypeError, ValueError):
        raise InvalidKeyError("Caesar shift must be a whole number.") from None
    k = shift % 26
    if k == 0:
        raise InvalidKeyError("A shift of 0 (or a multiple of 26) leaves the text unchanged. Pick 1-25.")
    eff = -k if decrypt else k
    mode = "Decrypt" if decrypt else "Encrypt"

    tr = Trace(output="")
    tr.log(f"{mode} with shift k = {shift} (reduced to {k} because the alphabet has 26 letters).")
    tr.log("Formula: " + ("P = (C - k) mod 26" if decrypt else "C = (P + k) mod 26"))
    tr.log("Shifted alphabet:  " + "".join(_shift_letter(c, eff) for c in ALPHA))
    tr.log("Plain alphabet:    " + ALPHA)

    out = []
    for ch in text:
        new = _shift_letter(ch, eff)
        out.append(new)
        if ch.isascii() and ch.isalpha() and len(tr.table) < MAX_TRACE_LINES:
            p = ord(ch.upper()) - 65
            tr.table.append({"in": ch, "index": p, "calc": f"({p} {'-' if decrypt else '+'} {k}) mod 26 = {(p + eff) % 26}", "out": new})
    tr.output = "".join(out)
    tr.log("Non-letters (spaces, digits, punctuation) are copied unchanged; letter case is kept.")
    return tr


# --------------------------------------------------------------------------
# Vigenere
# --------------------------------------------------------------------------
def _clean_alpha_key(key: str, name: str) -> str:
    if key is None:
        raise InvalidKeyError(f"{name} key is required.")
    cleaned = "".join(c for c in key.upper() if c in ALPHA)
    if not cleaned:
        raise InvalidKeyError(f"{name} key must contain at least one English letter (A-Z).")
    return cleaned


def vigenere(text: str, key: str, decrypt: bool = False) -> Trace:
    """Vigenere: each letter is Caesar-shifted by the matching key letter.

    The key only advances on letters, so spaces/punctuation do not consume key
    characters (the most common convention).
    """
    _require_text(text)
    k = _clean_alpha_key(key, "Vigenere")
    tr = Trace(output="")
    tr.log(f"Key cleaned to letters only: '{k}' (length {len(k)}).")
    tr.log("Each key letter is a shift: A=0, B=1, ... Z=25.")
    tr.log("Formula: " + ("P_i = (C_i - K_i) mod 26" if decrypt else "C_i = (P_i + K_i) mod 26"))

    out, j = [], 0
    for ch in text:
        if ch.isascii() and ch.isalpha():
            kc = k[j % len(k)]
            s = ord(kc) - 65
            new = _shift_letter(ch, -s if decrypt else s)
            if len(tr.table) < MAX_TRACE_LINES:
                tr.table.append({"in": ch, "key": kc, "shift": s, "out": new})
            out.append(new)
            j += 1
        else:
            out.append(ch)
    tr.output = "".join(out)
    tr.log(f"Key was repeated across {j} letters: " + (k * (j // len(k) + 1))[:min(j, 60)])
    return tr


# --------------------------------------------------------------------------
# Playfair
# --------------------------------------------------------------------------
def playfair_square(key: str) -> list[list[str]]:
    """Build the 5x5 key square. I and J share one cell."""
    k = _clean_alpha_key(key, "Playfair").replace("J", "I")
    seen: list[str] = []
    for c in k + ALPHA.replace("J", ""):
        if c not in seen:
            seen.append(c)
    return [seen[r * 5:(r + 1) * 5] for r in range(5)]


def _positions(square: list[list[str]]) -> dict[str, tuple[int, int]]:
    return {square[r][c]: (r, c) for r in range(5) for c in range(5)}


def _digraphs(letters: str) -> list[str]:
    """Split into pairs; insert a filler X between doubled letters, pad odd length."""
    pairs, i = [], 0
    while i < len(letters):
        a = letters[i]
        b = letters[i + 1] if i + 1 < len(letters) else None
        filler = "Q" if a == "X" else "X"
        if b is None:
            pairs.append(a + filler)
            i += 1
        elif a == b:
            pairs.append(a + filler)
            i += 1
        else:
            pairs.append(a + b)
            i += 2
    return pairs


def playfair(text: str, key: str, decrypt: bool = False) -> Trace:
    """Playfair digraph cipher (5x5 square, I/J merged, X as filler).

    Output is uppercase letters only. On decryption, filler letters are left in
    place because they cannot be removed unambiguously.
    """
    _require_text(text)
    square = playfair_square(key)
    pos = _positions(square)
    letters = "".join(c for c in text.upper() if c in ALPHA).replace("J", "I")
    if not letters:
        raise InvalidInputError("Playfair needs at least one English letter in the input.")
    if decrypt and len(letters) % 2:
        raise InvalidInputError("Playfair ciphertext must have an even number of letters.")

    tr = Trace(output="")
    tr.log("Key square (I and J share a cell):")
    for row in square:
        tr.log("    " + " ".join(row))
    pairs = [letters[i:i + 2] for i in range(0, len(letters), 2)] if decrypt else _digraphs(letters)
    if not decrypt:
        tr.log("Text split into digraphs (X inserted between doubled letters / to pad): " + " ".join(pairs))
    step = -1 if decrypt else 1

    out = []
    for pair in pairs:
        a, b = pair[0], pair[1]
        (ra, ca), (rb, cb) = pos[a], pos[b]
        if ra == rb:
            rule = "same row -> take letter to the " + ("left" if decrypt else "right")
            na, nb = square[ra][(ca + step) % 5], square[rb][(cb + step) % 5]
        elif ca == cb:
            rule = "same column -> take letter " + ("above" if decrypt else "below")
            na, nb = square[(ra + step) % 5][ca], square[(rb + step) % 5][cb]
        else:
            rule = "rectangle -> swap columns"
            na, nb = square[ra][cb], square[rb][ca]
        out.append(na + nb)
        if len(tr.table) < MAX_TRACE_LINES:
            tr.table.append({"in": pair, "rule": rule, "out": na + nb})
    tr.output = "".join(out)
    if decrypt:
        tr.log("Note: filler X letters (and J->I) cannot be undone automatically; read them in context.")
    return tr
