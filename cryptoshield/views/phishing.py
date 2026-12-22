import pandas as pd
import streamlit as st

from ai import phishing
from ui.models import phishing_model
from ui.theme import KIND_BY_LABEL, badges, guarded, how_it_works, page, section, verdict

page("AI Security", "Phishing Detector",
     "Classifies a message as Legitimate, Spam or Phishing, and shows the words and "
     "red flags behind the decision.")

badges(("Bonus feature", "info"), ("TF-IDF + Logistic Regression", "info"))

pipe, report = phishing_model()

how_it_works("""
**Model.** Text → **TF-IDF** (how important each word and word pair is) → **Logistic Regression** with 3 classes.
Before vectorising, links are replaced by tokens like `__url__`, `__ipurl__`, `__shorturl__`, so the model learns
*kinds* of links instead of memorising domains.

**Explanation.** For the predicted class we multiply each word's TF-IDF weight by the model's coefficient.
The largest products are the words that pushed the decision most.

**Defence in depth.** Rule-based red flags (urgency, credential requests, raw-IP links, look-alike domains) run
alongside the model. If the model says *Legitimate* but a high-severity flag fires, the final verdict becomes
**Suspicious**. The model and rules each cover the other's blind spots.

Brand names in the training data are fictional.
""")

SAMPLES = {
    "Phishing": "Dear customer, your NileBank account has been suspended due to unusual activity. "
                "Verify your account within 24 hours: http://nilebank-secure-login.xyz/verify",
    "Spam": "CONGRATULATIONS!!! You are today's lucky winner of $1,000! Claim your prize now at http://win7.click",
    "Legitimate": "Hi Sara, are we still meeting Thursday at 2 pm to review the cryptography slides?",
    "Tricky": "ParcelGo: your shipment is on hold, a small fee of EGP 35 is required http://45.12.88.9/pay",
}


def _load(name: str) -> None:
    st.session_state["msg_in"] = SAMPLES[name]


cols = st.columns(len(SAMPLES))
for col, name in zip(cols, SAMPLES):
    col.button(f"{name} sample", on_click=_load, args=(name,), use_container_width=True,
               icon=":material/description:")

text = st.text_area("Message", key="msg_in", height=130, placeholder="Paste an email or SMS...")
if st.button("Analyse message", type="primary", icon=":material/policy:"):
    with guarded("Message analysis"):
        v = phishing.classify(text, pipe)
        left, right = st.columns([1, 2])
        with left:
            verdict(v.final if v.final in KIND_BY_LABEL else "Suspicious", f"ML label: {v.label}")
            st.metric("Risk score", f"{v.risk_score}/100")
            for lbl in phishing.LABELS:
                st.progress(v.probabilities[lbl], text=f"{lbl}: {v.probabilities[lbl]:.1%}")
        with right:
            section("Red flags", note="rule-based")
            if v.flags:
                badges(*[(f, "bad" if f.startswith(phishing.HIGH_SEVERITY) else "warn") for f in v.flags])
            else:
                st.caption("None found.")
            section(f"Words that pushed toward {v.label}")
            if v.top_terms:
                st.dataframe(pd.DataFrame(v.top_terms, columns=["term", "contribution"]).round(3),
                             hide_index=True)

section("Model evaluation")
real = phishing.evaluate_realistic(pipe)
m1, m2 = st.columns(2)
m1.metric("Held-out synthetic accuracy", f"{report.accuracy:.1%}")
m2.metric("Hand-written realistic set", f"{real['accuracy']:.1%}", f"{len(real['rows'])} unseen messages",
          delta_color="off")
st.caption("The synthetic score is optimistic because test messages share templates with training. "
           "The realistic set was written separately and is the more honest measure.")
st.dataframe(pd.DataFrame(real["rows"]), hide_index=True)
