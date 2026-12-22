import pandas as pd
import streamlit as st

from core import classical
from ui.theme import badges, guarded, how_it_works, page, section

page("Cryptography", "Classical Ciphers",
     "Hand-written implementations of three historical ciphers. Each run shows exactly what happened, letter by letter.")
badges(("Teaching only: the Cryptanalysis Lab breaks these in milliseconds", "warn"))

EXPLAIN = {
    "Caesar": """
**Idea.** Shift every letter a fixed number of places: with shift 3, A→D, B→E, …, Z→C.

**Math.** Number the letters A=0 … Z=25. Encrypt: `C = (P + k) mod 26`. Decrypt: `P = (C − k) mod 26`.
The `mod 26` wraps the alphabet around, so Z+3 lands on C.

**Key.** A single number from 1 to 25. That gives only **25 possible keys**, so an attacker just tries them all (brute force).
""",
    "Vigenère": """
**Idea.** Use a keyword. Each key letter is its own Caesar shift (A=0, B=1, …), and the keyword repeats along the message.

**Math.** `C_i = (P_i + K_(i mod m)) mod 26`, where *m* is the key length.

**Why it is stronger than Caesar.** The same plaintext letter can become different ciphertext letters, which flattens letter frequencies.
**Why it still breaks.** The key repeats, so every *m*-th letter uses the same shift. Find *m* (Index of Coincidence) and each column becomes an easy Caesar cipher.
""",
    "Playfair": """
**Idea.** Encrypt **pairs** of letters (digraphs) using a 5×5 square built from the keyword (I and J share a cell).

**Preparation.** Split the text into pairs; if a pair has two identical letters, insert an `X`; pad an odd length with `X`.

**Rules for each pair:**
1. Same row → take the letter to the right (left when decrypting).
2. Same column → take the letter below (above when decrypting).
3. Otherwise they form a rectangle → swap the columns.

Because it works on pairs, single-letter frequency analysis does not work directly, but digraph frequencies still leak.
""",
}

c1, c2 = st.columns([2, 1])
cipher = c1.radio("Cipher", list(EXPLAIN), horizontal=True)
mode = c2.radio("Mode", ["Encrypt", "Decrypt"], horizontal=True)
how_it_works(EXPLAIN[cipher])

text = st.text_area("Input text", value="Meet me at the library at noon", height=110)
if cipher == "Caesar":
    key = st.text_input("Shift (whole number 1-25)", value="3",
                        help="Typed as text on purpose: try 'abc' to see input validation.")
else:
    key = st.text_input("Keyword (letters only)", value="SHIELD")

if st.button(f"{mode} with {cipher}", type="primary", icon=":material/play_arrow:"):
    decrypt = mode == "Decrypt"
    with guarded(f"{cipher} {mode.lower()}"):
        if cipher == "Caesar":
            trace = classical.caesar(text, key, decrypt)
        elif cipher == "Vigenère":
            trace = classical.vigenere(text, key, decrypt)
        else:
            trace = classical.playfair(text, key, decrypt)
        st.session_state["classical_result"] = (cipher, mode, trace, key)

if "classical_result" in st.session_state:
    cipher_r, mode_r, trace, key_r = st.session_state["classical_result"]
    section(f"{mode_r}ed with {cipher_r}")
    st.code(trace.output, language=None)

    left, right = st.columns([3, 2])
    with left:
        section("Step by step")
        for i, line in enumerate(trace.steps, 1):
            st.markdown(f"{i}. `{line}`" if line.startswith("    ") else f"{i}. {line}")
    with right:
        if cipher_r == "Playfair":
            section("Key square")
            st.dataframe(pd.DataFrame(classical.playfair_square(key_r)), hide_index=True)
    if trace.table:
        section("Per-character mapping", note=f"first {len(trace.table)} entries")
        st.dataframe(pd.DataFrame(trace.table), hide_index=True)
