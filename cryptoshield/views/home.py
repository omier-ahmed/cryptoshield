import streamlit as st

from core import classical
from ui import guilloche
from ui.models import password_model
from ui.theme import badge, section

_, report = password_model()

# ------------------------------------------------------------------ hero
shift = 3
wordmark = "CryptoShield"
cipher = classical.caesar(wordmark, shift).output

seals = "".join(badge(t, k) for t, k in (
    ("AES-256-GCM", "ok"), ("PBKDF2 600k", "ok"), ("RSA-2048 OAEP / PSS", "ok"), ("SHA-256 / SHA-512", "ok"),
    ("Random Forest AI", "info"), ("Classical ciphers: teaching only", "warn")))

st.html(f"""
<div class="cs-hero">
  <div>
    <h1 class="cs-wordmark">{wordmark}</h1>
    <div class="cs-cipherline">
      <span class="k">Caesar +{shift}</span><span class="ct">{cipher}</span>
    </div>
    <p class="lede">Encrypt, hash, sign and break ciphers in one workbench, with a machine-learning model
    that judges your password before you trust it with your data. Every operation explains what it just did.</p>
    <div class="cs-seals">{seals}</div>
  </div>
  <div>{guilloche.rosette()}</div>
</div>
""")

st.html(f"""
<div class="cs-ledger">
  <div><b>10</b><span>algorithms implemented</span></div>
  <div><b>{report.accuracy:.2%}</b><span>AI model accuracy on unseen passwords</span></div>
  <div><b>{report.baseline_accuracy:.2%}</b><span>a typical website rule, same test set</span></div>
  <div><b>{report.n_train + report.n_test:,}</b><span>labelled training passwords</span></div>
</div>
""")

# ------------------------------------------------------------------ module index
section("Modules")

GROUPS = {
    "Cryptography": [
        ("history_edu", "Classical Ciphers", "classical",
         "Caesar, Vigenère and Playfair, written by hand, with a letter-by-letter trace."),
        ("lock", "Modern Crypto", "modern_crypto",
         "AES-256-GCM for text and files, RSA keys with OAEP and PSS, SHA-256/512 hashing and verification."),
        ("search", "Cryptanalysis Lab", "cryptanalysis",
         "Brute-force Caesar, read letter frequencies and recover a Vigenère key without knowing it."),
    ],
    "AI security": [
        ("password", "AI Password Analyzer", "ai_password",
         "Strength class, confidence, feature breakdown, tips and an offline crack-time estimate."),
        ("phishing", "Phishing Detector", "phishing",
         "Labels a message Legitimate, Spam or Phishing and shows the words and red flags behind it."),
    ],
    "Evaluation": [
        ("speed", "Performance", "performance", "Every algorithm timed on 1 KB, 100 KB and 1 MB inputs."),
        ("fact_check", "Test Results", "test_results", "Runs the full pytest suite and lists every pass and fail."),
    ],
}
rows = []
for group, mods in GROUPS.items():
    rows.append(f'<div class="cs-index-group">{group}</div>')
    for icon, name, path, desc in mods:
        rows.append(f'<a class="cs-mod" href="./{path}" target="_self"><span class="ico">{icon}</span>'
                    f'<span class="cs-mod-name">{name}</span><span class="cs-mod-desc">{desc}</span></a>')
st.html("".join(rows))

# ------------------------------------------------------------------ demo route
section("Live demo route", note="about 6 minutes")
st.html("""
<ol class="cs-route">
  <li><b>Classical Ciphers.</b> Encrypt a sentence with Vigenère and walk through the step table.</li>
  <li><b>Cryptanalysis Lab.</b> Paste that ciphertext and recover the key without knowing it.</li>
  <li><b>Modern Crypto, AES.</b> Type the weak password <code>summer2024</code> and watch the AI warning appear.
      Encrypt, then press <b>Tamper and decrypt</b> to see GCM reject a modified ciphertext.</li>
  <li><b>Modern Crypto, RSA.</b> Generate keys, sign a message, change one letter, and verify again: invalid.</li>
  <li><b>Modern Crypto, Hashing.</b> In the avalanche demo, one changed character flips about half the bits.</li>
  <li><b>AI Password Analyzer.</b> Compare <code>P@ssw0rd</code>, <code>Summer2024!</code> and a generated passphrase.</li>
  <li><b>Test Results.</b> Run the suite live and show the pass rate.</li>
</ol>
""")
