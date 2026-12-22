"""CryptoShield entry point.

Run from the project folder:  streamlit run app.py

`st.navigation` builds a grouped sidebar with icons. The page scripts live in views/.
The folder is deliberately not called pages/: Streamlit auto-lists that folder in its legacy
mode, which can bypass this file when a sub-page URL is opened first.
"""
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:  # make `core`, `ai`, `ui` importable from any page
    sys.path.insert(0, str(ROOT))

st.set_page_config(page_title="CryptoShield", page_icon=":material/shield_lock:", layout="wide")

from ui.theme import inject_css  # noqa: E402  (needs the sys.path fix above)

inject_css()

try:
    st.logo(str(ROOT / "assets" / "logo.svg"), size="large", icon_image=str(ROOT / "assets" / "mark.svg"))
except Exception:  # older Streamlit without st.logo / SVG support
    st.sidebar.markdown("### CryptoShield")

P = "views/"
nav = st.navigation({
    "Start": [
        st.Page(P + "home.py", title="Dashboard", icon=":material/space_dashboard:", default=True),
    ],
    "Cryptography": [
        st.Page(P + "classical.py", title="Classical Ciphers", icon=":material/history_edu:"),
        st.Page(P + "modern_crypto.py", title="Modern Crypto", icon=":material/lock:"),
        st.Page(P + "cryptanalysis.py", title="Cryptanalysis Lab", icon=":material/search:"),
    ],
    "AI Security": [
        st.Page(P + "ai_password.py", title="AI Password Analyzer", icon=":material/password:"),
        st.Page(P + "phishing.py", title="Phishing Detector", icon=":material/phishing:"),
    ],
    "Evaluation": [
        st.Page(P + "performance.py", title="Performance", icon=":material/speed:"),
        st.Page(P + "test_results.py", title="Test Results", icon=":material/fact_check:"),
    ],
    "Info": [
        st.Page(P + "about.py", title="About & Credits", icon=":material/info:"),
    ],
})

with st.sidebar:
    st.html('<div class="cs-side-note"><b>Educational security toolkit, v1.0</b><br>'
            "Keys and passwords live only in this session's memory. Nothing is written to disk.</div>")

nav.run()
