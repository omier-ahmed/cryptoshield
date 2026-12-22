import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from core import classical
from core import cryptanalysis as ca
from ui.theme import BRASS, INFO, guarded, how_it_works, page, section, style_axes, style_legend

page("Cryptography", "Cryptanalysis Lab",
     "Break the classical ciphers without knowing the key. This is why we never use them for real security.")

SAMPLE = ("It was the best of times it was the worst of times it was the age of wisdom it was the age of "
          "foolishness it was the epoch of belief it was the epoch of incredulity it was the season of light")


def freq_chart(text: str, title: str) -> plt.Figure:
    freqs = ca.frequencies(text)
    fig, ax = plt.subplots(figsize=(10, 3.2), dpi=150)
    x = list(freqs)
    ax.bar(x, list(freqs.values()), color=BRASS, width=0.72, label="This text")
    ax.plot(x, ca.ENGLISH_FREQ, color=INFO, marker="o", ms=3.5, lw=1.4, label="Normal English")
    ax.set_ylabel("% of letters")
    style_axes(fig, ax, title)
    style_legend(ax)
    fig.tight_layout()
    return fig


t1, t2, t3 = st.tabs(["Caesar brute force", "Frequency analysis", "Vigenère key recovery"])

with t1:
    how_it_works("""
Caesar has only **25 keys**, so we try every one. To pick the right answer automatically we score each candidate
with the **chi-squared statistic**: how far its letter counts are from normal English. The lowest score wins.
A computer does all 25 tries in microseconds.
""")
    default = classical.caesar(SAMPLE, 7).output
    ct = st.text_area("Caesar ciphertext", default, height=100, key="bf_ct")
    if st.button("Try all 25 shifts", type="primary", icon=":material/bolt:"):
        with guarded("Brute force"):
            rows = ca.caesar_bruteforce(ct)
            best = rows[0]
            st.success(f"Most likely shift: **{best['shift']}**", icon=":material/key:")
            st.code(best["candidate"], language=None)
            st.dataframe(pd.DataFrame(rows), hide_index=True, height=320)

with t2:
    how_it_works("""
In English, **E, T, A, O** are the most common letters. A substitution cipher only *relabels* letters,
so the shape of the bar chart survives: a Caesar shift slides the whole pattern sideways.
Vigenère spreads the counts out and makes the chart flatter, which is the hint that a longer key is in use.
""")
    ft = st.text_area("Text to analyse", classical.caesar(SAMPLE, 7).output, height=100, key="fa_t")
    with guarded("Frequency analysis"):
        if not ca.letters_only(ft):
            raise ValueError("The text contains no letters.")
        st.pyplot(freq_chart(ft, "Letter frequency"))
        top = sorted(ca.frequencies(ft).items(), key=lambda kv: -kv[1])[:4]
        st.caption("Most frequent letters: " + ", ".join(f"{c} ({p:.1f}%)" for c, p in top)
                   + f" · Index of Coincidence: {ca.index_of_coincidence(ca.letters_only(ft)):.4f} "
                     f"(English ≈ {ca.ENGLISH_IOC}, random ≈ {ca.RANDOM_IOC:.3f})")

with t3:
    how_it_works("""
1. **Find the key length *m*.** For each guess *m*, split the ciphertext into *m* columns (every *m*-th letter).
   If *m* is right, each column is plain Caesar text and its **Index of Coincidence** (the chance two random letters match)
   jumps to about **0.066** like English. Wrong guesses stay near **0.038** (random).
2. **Solve each column** as a Caesar cipher using chi-squared, which gives one key letter per column.
3. Multiples of the true length also score high, so we choose the **smallest** length that looks like English.

Needs enough text: roughly 20+ letters per key letter.
""")
    key_demo = st.text_input("Secret key used to create the demo ciphertext", "SHIELD", key="vk")
    with guarded("Demo"):
        demo_ct = classical.vigenere(SAMPLE, key_demo).output if key_demo else ""
    vct = st.text_area("Vigenère ciphertext (or paste your own)", demo_ct, height=110, key="v_ct")
    if st.button("Recover key", type="primary", icon=":material/key:"):
        with guarded("Vigenère attack"):
            r = ca.vigenere_crack(vct)
            st.success(f"Estimated key length **{r['key_length']}** · recovered key **{r['key']}**",
                       icon=":material/lock_open:")
            st.code(r["plaintext"], language=None)
            df = pd.DataFrame(r["ioc_table"])
            section("Average Index of Coincidence per key-length guess")
            st.bar_chart(df, x="key_length", y="avg_ioc", color=BRASS)
