import pandas as pd
import streamlit as st

from ai import predictor
from ai.dataset import LABELS
from ui.models import password_model
from ui.theme import KIND_BY_LABEL, badges, guarded, how_it_works, page, section, verdict

page("AI Security", "AI Password Analyzer",
     "A Random Forest trained on 9,000 attacker-style passwords judges how guessable yours is, "
     "and explains why.")

model, report = password_model()


def _fill(generator, n: int) -> None:
    """Button callback: runs BEFORE the rerun, so it may set the input widget's value."""
    st.session_state["pw_input"] = generator(n)


how_it_works("""
**1 · Dataset (`ai/dataset.py`).** No downloads. A generator builds 9,000 passwords from recipes that copy real habits,
each with a known label: leaked passwords, *name + year*, `qwerty` walks, leetspeak words, random strings, passphrases.

**2 · Features (`ai/features.py`).** Each password becomes 18 numbers: length, counts of lower/upper/digits/symbols,
number of character classes, brute-force pool bits, Shannon entropy, unique-character ratio, longest repeat, longest
sequence (`abc`, `321`), longest keyboard walk, longest dictionary word (after undoing leetspeak), dictionary coverage,
common-password flag, year present, trailing digits, "only first letter capital".

**3 · Model (`ai/train_model.py`).** A Random Forest of 200 decision trees votes. The share of votes is the **confidence**.
It is tested on 25% of the data it never saw, and compared with a typical website rule ("8+ chars and 2 classes").

**4 · Crack time.** We estimate the attacker's search space (dictionary words cost about 14 bits each, not per letter),
then assume an offline GPU attack at 10 billion guesses per second. It is a rough order-of-magnitude figure.

**Privacy.** The password is analysed in memory only; it is never stored or logged.
""")

c1, c2 = st.columns([3, 1])
pw = c1.text_input("Password to analyse", type="password", placeholder="Type a password...",
                   key="pw_input")
c2.write("")
c2.write("")
show = c2.toggle("Show", help="Reveal the typed password")
if show and pw:
    st.code(pw, language=None)

if pw:
    with guarded("Password analysis"):
        v = predictor.analyze(pw, model)
        left, right = st.columns([1, 2])
        with left:
            verdict(v.label, f"Model confidence {v.confidence:.1%}")
            badges((f"Crack time: {v.crack_time}", "info"), (f"≈ {v.guess_bits:.0f} bits", "info"),
                   (f"Rule-based says: {v.baseline_label}", KIND_BY_LABEL[v.baseline_label]))
            for lbl in LABELS:
                st.progress(v.probabilities[lbl], text=f"{lbl}: {v.probabilities[lbl]:.1%}")
        with right:
            section("How to improve it")
            for tip in v.tips:
                st.markdown(f"- {tip}")
        section("Feature breakdown", note="what the model saw")
        feats = pd.DataFrame([
            {"feature": k, "value": round(val, 2), "model importance": report.importances.get(k, 0.0)}
            for k, val in v.features.items()
        ]).sort_values("model importance", ascending=False)
        st.dataframe(feats, hide_index=True,
                     column_config={"model importance": st.column_config.ProgressColumn(
                         min_value=0.0, max_value=max(report.importances.values()), format="%.3f")})

section("Generate a strong password")
g1, g2, g3 = st.columns(3)
length = g1.slider("Random password length", 12, 32, 16)
g1.button("Random password", icon=":material/casino:", on_click=_fill, args=(predictor.generate_password, length))
words = g2.slider("Passphrase words", 4, 8, 5)
g2.button("Passphrase", icon=":material/text_fields:", on_click=_fill, args=(predictor.generate_passphrase, words))
g3.caption("Generated with Python's `secrets` module (a cryptographically secure RNG), "
           "then loaded into the analyser above.")

section("Model evaluation", note="25% held-out test split")
m1, m2, m3 = st.columns(3)
m1.metric("Test accuracy", f"{report.accuracy:.2%}")
m2.metric("Rule-based baseline", f"{report.baseline_accuracy:.2%}",
          f"{(report.accuracy - report.baseline_accuracy) * 100:+.1f} pts for ML")
m3.metric("Train / test", f"{report.n_train:,} / {report.n_test:,}")
e1, e2 = st.columns(2)
with e1:
    st.markdown("**Precision, recall and F1 per class**")
    st.dataframe(pd.DataFrame({k: report.report[k] for k in LABELS}).T.round(3))
with e2:
    st.markdown("**Confusion matrix** (rows = true, columns = predicted)")
    st.dataframe(pd.DataFrame(report.confusion, index=LABELS, columns=LABELS))
st.caption("Limitation: the test set comes from the same generator as the training set, so real-world accuracy "
           "will be lower. The vocabulary is small, so words outside it look random to the model.")
