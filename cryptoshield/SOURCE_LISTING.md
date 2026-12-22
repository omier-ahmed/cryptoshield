# CryptoShield: full source listing

## Folder tree

```
work/
├── .gitignore
├── .streamlit
│   └── config.toml
├── PRESENTATION_GUIDE.md
├── README.md
├── SOURCE_LISTING.md
├── ai
│   ├── __init__.py
│   ├── dataset.py
│   ├── features.py
│   ├── model.joblib
│   ├── phishing.py
│   ├── phishing_model.joblib
│   ├── predictor.py
│   ├── train_model.py
│   └── vocab.py
├── app.py
├── assets
│   ├── logo.svg
│   └── mark.svg
├── core
│   ├── __init__.py
│   ├── aes_module.py
│   ├── benchmark.py
│   ├── classical.py
│   ├── cryptanalysis.py
│   ├── errors.py
│   ├── hashing.py
│   └── rsa_module.py
├── pytest.ini
├── requirements.txt
├── run.bat
├── static
│   ├── band.svg
│   ├── fonts
│   │   ├── JetBrainsMono.woff2
│   │   ├── LICENSE-JetBrainsMono.txt
│   │   ├── LICENSE-SchibstedGrotesk.txt
│   │   └── SchibstedGrotesk.woff2
│   └── rosette.svg
├── tests
│   ├── conftest.py
│   ├── test_aes.py
│   ├── test_ai.py
│   ├── test_classical.py
│   ├── test_cryptanalysis.py
│   ├── test_hashing.py
│   └── test_rsa.py
├── ui
│   ├── __init__.py
│   ├── guilloche.py
│   ├── models.py
│   └── theme.py
└── views
    ├── about.py
    ├── ai_password.py
    ├── classical.py
    ├── cryptanalysis.py
    ├── home.py
    ├── modern_crypto.py
    ├── performance.py
    ├── phishing.py
    └── test_results.py
```

Binary files not shown: `ai/model.joblib`, `ai/phishing_model.joblib` (regenerate with `python -m ai.train_model`), and the bundled fonts in `static/fonts/`.
Generated files not shown: `static/rosette.svg`, `static/band.svg` (regenerate with `python -m ui.guilloche`).

## `.gitignore`

````text
__pycache__/
*.pyc
.venv/
.pytest_cache/
ai/password_dataset.csv
*.csh

````

## `PRESENTATION_GUIDE.md`

````markdown
# How to explain each part in the presentation

Suggested split for a team of 5-8: one speaker per block below. Each block names the file to open if the
examiner asks to see code, the live demo, and likely questions with short answers.

---

## 1. Classical ciphers (`core/classical.py`, page *Classical Ciphers*)

**Explain.** Number the letters A=0 to Z=25.
* Caesar: `C = (P + k) mod 26`. The mod wraps Z back to A. There are only 25 useful keys.
* Vigenère: each key letter is its own shift, and the key repeats. The same plaintext letter can encrypt to different letters.
* Playfair: a 5×5 square from the keyword, encrypting pairs. Three rules: same row → right, same column → down, otherwise rectangle → swap columns.

**Demo.** Encrypt "Meet me at the library at noon" with Vigenère `SHIELD` and read the step table aloud.

**Questions.**
* *Why is a shift of 26 rejected?* 26 mod 26 = 0, so the text would not change.
* *Why insert X in Playfair?* A pair of identical letters has no rule (same cell), so they must be separated.
* *Why does decrypting Playfair keep the X?* We cannot tell a filler X from a real X.

## 2. Cryptanalysis (`core/cryptanalysis.py`, page *Cryptanalysis Lab*)

**Explain.**
* Caesar brute force: try all 25 keys and score each with chi-squared against English letter frequencies.
* Index of Coincidence: the probability that two random letters match. English ≈ 0.066, random ≈ 0.038.
* For Vigenère, split the text into *m* columns. The right *m* makes every column look like English. Then each column is a Caesar cipher.

**Demo.** Paste the Vigenère ciphertext from step 1 and recover `SHIELD`.

**Questions.**
* *Why choose the smallest English-like key length?* Multiples of the real length (12 for a 6-letter key) also score high.
* *When does the attack fail?* With too little text (fewer than ~20 letters per key letter) or a key as long as the message (one-time pad).

## 3. AES-256-GCM (`core/aes_module.py`, page *Modern Crypto → AES*)

**Explain.**
* Symmetric: one key encrypts and decrypts. AES-256 runs 14 rounds of SubBytes, ShiftRows, MixColumns and AddRoundKey on 128-bit blocks.
* GCM gives confidentiality **and** integrity through a 16-byte authentication tag.
* PBKDF2-HMAC-SHA256 with 600,000 iterations and a random salt turns a password into a 256-bit key.
* Container format: `CSH1 | iterations | salt | nonce | ciphertext+tag`. The header is authenticated as AAD.

**Demo.**
1. Type `summer2024` and show the AI warning.
2. Encrypt, then decrypt.
3. Press *Tamper + decrypt* and show the rejection.
4. Encrypt a file and decrypt it again.

**Questions.**
* *Is it a problem that the salt and nonce are stored in plaintext?* No. They are not secret; they only need to be unique.
* *Why can't the app tell "wrong password" from "tampered"?* GCM only knows that the tag does not match. Not saying which happened also gives attackers less information.
* *What happens if a nonce is reused?* With the same key, GCM leaks the XOR of the two plaintexts and allows tag forgery. We use a random nonce and a fresh salt (and so a fresh key) on every encryption.
* *Why 600k iterations?* That is OWASP's guidance for PBKDF2-SHA256. The Performance page shows each guess costs ~90 ms.

## 4. RSA (`core/rsa_module.py`, page *Modern Crypto → RSA*)

**Explain.**
* `n = p·q`, `e = 65537`, `d = e⁻¹ mod φ(n)`. Security rests on how hard it is to factor *n*.
* OAEP adds randomness, which is why the same message gives a different ciphertext each time.
* Message limit: 256 − 2·32 − 2 = 190 bytes, hence hybrid mode.
* PSS signature: sign the SHA-256 hash with the private key; anyone verifies with the public key.

**Demo.** Generate keys, sign "approve invoice", change one character, verify (*invalid*). Then try a 200-character message without hybrid mode (friendly error) and with it.

**Questions.**
* *Encrypt with which key, sign with which?* Encrypt with the receiver's public key; sign with your own private key.
* *Why is verification fast but signing slow?* *e* is small (65537), while *d* is a 2048-bit exponent.
* *Why not textbook RSA?* It is deterministic, so equal messages can be spotted, and it is malleable.

## 5. Hashing (`core/hashing.py`, page *Modern Crypto → Hashing*)

**Explain.**
* A hash is one-way and fixed-size, with no key.
* Key properties: pre-image resistance, collision resistance, avalanche.
* HMAC adds a key, so only key holders can produce a valid tag.
* MD5 and SHA-1 are broken by practical collisions.

**Demo.** The avalanche tab shows about 50% of bits flipping. Paste a digest into Verify, then change the message.

**Questions.**
* *Hash vs encryption?* A hash cannot be reversed and uses no key.
* *Why constant-time compare?* An early-exit comparison leaks how many leading characters matched.
* *Why not plain SHA-256 for passwords?* It is too fast. Use a slow KDF with a salt (PBKDF2, bcrypt, Argon2).

## 6. AI Password Analyzer (`ai/`, page *AI Password Analyzer*)

**Explain the pipeline.**
1. `dataset.py`: 9,000 passwords generated from labelled recipes that copy real habits. No download is needed, and a fixed seed makes it reproducible.
2. `features.py`: 18 features, including length, character classes, entropy, repeats, sequences, keyboard walks, dictionary words after undoing leetspeak, years and trailing digits.
3. `train_model.py`: Random Forest, 200 trees, 75/25 stratified split. It reports accuracy, precision, recall, F1 and the confusion matrix, against a rule-based baseline (≈ 74% vs ≈ 99.9%).
4. `predictor.py`: confidence is the share of tree votes. Crack time is estimated from attacker-aware bits at 10¹⁰ guesses/s.
5. Link to crypto: the AES tab calls the same model and warns before a weak password is used.

**Demo.** Compare `P@ssw0rd` (looks complex, rated Weak), `Summer2024!` (Medium) and a generated passphrase (Strong).
Point out that the rule-based baseline rates `P@ssw0rd` as Medium.

**Questions.**
* *Why a Random Forest?* It works with mixed-scale features without normalisation, resists overfitting by averaging many trees, and exposes feature importances.
* *Isn't 99.9% suspicious?* Yes. The test data comes from the same generator, so real-world accuracy is lower. That is stated on the page and in the README.
* *Is the typed password stored?* No. It is analysed in memory and never logged.
* *Why `secrets` and not `random` for the generator?* `random` is predictable (Mersenne Twister); `secrets` uses the OS CSPRNG.

## 7. Bonus: Phishing Detector (`ai/phishing.py`)

TF-IDF + Logistic Regression over Legitimate / Spam / Phishing. Explanations come from coefficient × TF-IDF weight.
Rule-based red flags provide defence in depth. Show the *Tricky* sample: the model misses it, but the raw-IP rule
overrides the verdict to *Suspicious*. This is a good way to discuss ML limitations.

## 8. Testing and performance (`tests/`, pages *Test Results* and *Performance*)

**Explain.** 96 tests in 6 files:
* Known vectors: NIST SHA-256/512, RFC 4231 HMAC, textbook Vigenère and Playfair.
* Round trips.
* Failure cases: wrong password, wrong RSA key, flipped bits in ciphertext/tag/salt/header, invalid Base64, bad files, non-numeric shift, empty input, oversized RSA message, wrong passphrase.
* ML thresholds: accuracy, obvious weak and strong passwords.

**Demo.** Press *Run all tests* (all green), then run the benchmark and explain AES ≫ RSA ≫ pure-Python classical ciphers.

**Questions.**
* *How do you know AES really detects tampering?* `test_tampered_container_rejected` flips bits in three different regions.
* *Why the median in benchmarks?* It ignores one-off spikes from the operating system.

## 9. GUI design (`app.py`, `ui/theme.py`, `ui/guilloche.py`, `.streamlit/config.toml`)

**Explain.**
* The visual idea is **security printing**: the ink-blue paper, brass line-work and the rosette on the dashboard copy the
  *guilloché* patterns printed on banknotes and passports. Those patterns exist because they are hard to forge, which
  is the same job as authenticated encryption and signatures.
* The patterns are not images we downloaded. `ui/guilloche.py` draws them with math: each ring is a family of polar
  curves `r(θ) = R + a·sin(nθ + φ)`, and shifting the phase φ for every copy weaves the lines into a rope.
* One design system for every page: a header with breadcrumb, section headings, status "seals" (green = verified,
  amber = caution, red = rejected), and a rubber-stamp verdict for AI results.
* Two typefaces, bundled in `static/fonts` so the app works offline: Schibsted Grotesk for the interface and
  JetBrains Mono only where character alignment matters (ciphertext, keys, digests).
* Every algorithm has a "How it works" panel.
* One error handler (`ui.theme.guarded`) turns every failure into a friendly message, so users never see a stack trace.
* The crypto core has no GUI code, so the same functions are tested and used by the interface.

**Questions.**
* *Why is the page folder called `views/` and not `pages/`?* Streamlit treats a `pages/` folder specially (legacy
  multipage mode). Opening a sub-page URL first could then skip `app.py`, losing the navigation and theme.
* *Is the HTML safe?* All custom HTML is built from app-controlled text, and anything that can come from a user or a
  model (red flags, labels) is escaped with `html.escape` before it is shown.

````

## `README.md`

````markdown
# CryptoShield

A cryptography and AI security workbench with a Streamlit GUI. It implements classical ciphers by hand,
modern cryptography (AES-256-GCM, RSA-2048, SHA-256/512), a cryptanalysis lab, and an **AI Password Strength
Analyzer** (Random Forest) that is wired into AES encryption. A bonus phishing-message detector is included.
96 pytest tests cover success and failure cases, and they can be run from inside the app.

## Features

| Area | What it does |
|---|---|
| Classical ciphers | Caesar, Vigenère, Playfair, written by hand, with a step-by-step trace and per-letter table |
| AES-256-GCM | Password → key with PBKDF2-HMAC-SHA256 (600k iterations, random 16-byte salt); text and file encryption; tamper demo |
| RSA-2048 | Key generation (optional passphrase-protected PEM), OAEP encrypt/decrypt, PSS sign/verify, hybrid RSA+AES |
| Hashing | SHA-256, SHA-512 (+ SHA3-256, BLAKE2b, and legacy MD5/SHA-1 for comparison), file hashing, verification, HMAC, avalanche demo |
| Cryptanalysis | Caesar brute force with chi-squared ranking, frequency chart, Vigenère key length (IoC) and full key recovery |
| AI Password Analyzer | Class (Weak/Medium/Strong), confidence, 18-feature breakdown, tips, crack-time estimate, secure generator |
| AI ↔ crypto link | The AES tab rates your password with the model and warns before you encrypt with a weak one |
| Phishing Detector (bonus) | TF-IDF + Logistic Regression, word-level explanation, rule-based red flags, hybrid "Suspicious" override |
| Performance | All algorithms on 1 KB / 100 KB / 1 MB, plus PBKDF2 cost and RSA operations; table, charts, CSV |
| Test Results | Runs `pytest` in a subprocess and shows every pass/fail |

## Setup on Windows

**Quickest:** double-click `run.bat`. It creates the environment on the first run, installs the packages and opens
the app in your browser at http://localhost:8501. Keep its window open while you use the app.

Or by hand:

Requires **Python 3.11 or newer** (check with `py --version`).

```powershell
cd cryptoshield
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The browser opens at http://localhost:8501. If PowerShell blocks `activate`, run
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or use `cmd` and `.venv\Scripts\activate.bat`.

Other commands:

```powershell
python -m pytest -v            # run all 96 tests
python -m ai.train_model       # retrain the password model, print metrics
python -m ai.dataset           # export the generated dataset to ai\password_dataset.csv
```

`ai/model.joblib` is pre-trained. If your scikit-learn version differs from the one that saved it, the app
retrains automatically on first start (about 3 seconds) and saves a compatible file.

## Project structure

```
cryptoshield/
├── app.py                  # entry point, grouped sidebar navigation
├── views/                  # one Streamlit script per page (not "pages/", see app.py)
├── core/                   # crypto engine: no GUI code, fully unit-tested
│   ├── classical.py        # Caesar, Vigenère, Playfair + step traces
│   ├── aes_module.py       # AES-256-GCM + PBKDF2, text and file container format
│   ├── rsa_module.py       # RSA keys, OAEP, PSS, hybrid
│   ├── hashing.py          # SHA family, HMAC, constant-time verify, avalanche
│   ├── cryptanalysis.py    # brute force, frequency analysis, IoC, Vigenère crack
│   ├── benchmark.py        # performance measurements
│   └── errors.py           # user-safe exception types
├── ai/
│   ├── vocab.py            # built-in word / common-password lists
│   ├── dataset.py          # labelled password generator
│   ├── features.py         # 18 features + crack-time estimate + tips
│   ├── train_model.py      # Random Forest training and evaluation
│   ├── predictor.py        # load model, analyse, generate passwords
│   ├── phishing.py         # bonus message classifier
│   ├── model.joblib        # pre-trained password model
│   └── phishing_model.joblib
├── ui/                     # design system (theme, guilloché patterns), friendly errors, cached models
├── static/                 # bundled fonts and generated SVG patterns (served by Streamlit)
├── tests/                  # pytest suite
├── assets/logo.svg
└── .streamlit/config.toml  # "Intaglio" theme: ink blue, brass, bundled fonts
```

## Security notes

* Classical ciphers are for teaching only; the Cryptanalysis Lab breaks them.
* AES-GCM is authenticated: a wrong password and modified data both fail the tag check, and no plaintext is released.
  The header (iterations, salt, nonce) is authenticated as associated data, so it cannot be downgraded.
* RSA uses OAEP and PSS padding, never textbook RSA or PKCS#1 v1.5.
* Randomness comes from `os.urandom` / `secrets`. Digest comparison uses `hmac.compare_digest`.
* Passwords and keys stay in session memory; nothing is logged or written to disk by the app.
* Only the project's own `.joblib` files are loaded (pickles can execute code).

## Known limitations

* The password model's test split comes from the same generator as its training data, so the 99.9% accuracy is
  optimistic. The vocabulary is small, so passphrases made from words outside it are treated as random.
* The phishing model is trained on synthetic templates. A separate hand-written set (22 messages) gives a more
  honest estimate, about 95%.
* Crack-time figures are order-of-magnitude estimates for an offline attack at 10¹⁰ guesses per second.

## Credits and inspiration

These two open-source projects inspired the **feature checklist only**. No code, file structure, function names,
text or UI layout was reused; the architecture, dataset generator, feature set and interface here are original.

* **LearnCrypt** by kamezamw: https://github.com/kamezamw/learncrypt
* **password-strength-ml** by abdulkadri05: https://github.com/abdulkadri05/password-strength-ml

````

## `app.py`

````python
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

````

## `pytest.ini`

````ini
[pytest]
testpaths = tests
addopts = -p no:cacheprovider

````

## `requirements.txt`

````text
streamlit>=1.50
cryptography>=42.0
scikit-learn>=1.4
joblib>=1.3
pandas>=2.1
numpy>=1.26
matplotlib>=3.8
pytest>=8.0

````

## `run.bat`

````text
@echo off
title CryptoShield
cd /d "%~dp0"

if not exist "app.py" (
  echo.
  echo The project files were not found next to run.bat.
  echo You probably opened run.bat from inside the zip file.
  echo Right-click CryptoShield.zip, choose "Extract All", then run run.bat from the extracted cryptoshield folder.
  echo.
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo [1/3] Creating the Python environment, first run only...
  py -m venv .venv 2>nul || python -m venv .venv
)
if not exist ".venv\Scripts\python.exe" (
  echo Python 3.11 or newer was not found. Install it from https://www.python.org/downloads/ and tick "Add python.exe to PATH".
  pause
  exit /b 1
)

echo [2/3] Checking packages, the first run takes a few minutes...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt

echo [3/3] Opening CryptoShield in your browser at http://localhost:8501
echo Keep this window open while you use the app. Close it to stop the app.
".venv\Scripts\python.exe" -m streamlit run app.py --server.port 8501
pause

````

## `.streamlit/config.toml`

````toml
# CryptoShield "Intaglio" theme: ink-blue security paper, brass engraving, paper-white text.
[theme]
base = "dark"
primaryColor = "#C9A35B"
backgroundColor = "#0F1B2D"
secondaryBackgroundColor = "#16243A"
textColor = "#EDE6D6"
borderColor = "#2A3B57"
linkColor = "#E2C489"
linkUnderline = false

redColor = "#D9695F"
orangeColor = "#E8A33D"
yellowColor = "#E8A33D"
greenColor = "#5FB3A1"
blueColor = "#8FB2E0"
violetColor = "#B29BD8"
grayColor = "#8C97A8"

codeBackgroundColor = "#0B1524"
codeTextColor = "#E2C489"

font = "Schibsted Grotesk, Segoe UI, Helvetica, Arial, sans-serif"
headingFont = "Schibsted Grotesk, Segoe UI, Helvetica, Arial, sans-serif"
codeFont = "JetBrains Mono, Consolas, monospace"
baseFontSize = 15
headingFontWeights = [700, 650, 600, 600, 600, 600]
headingFontSizes = ["3rem", "1.65rem", "1.3rem", "1.1rem", "1rem", "0.95rem"]
metricValueFontWeight = 650
baseRadius = "6px"
buttonRadius = "6px"

dataframeBorderColor = "#22324B"
dataframeHeaderBackgroundColor = "#13213A"
dataframeHeaderTextColor = "#C9BFA8"

[[theme.fontFaces]]
family = "Schibsted Grotesk"
url = "app/static/fonts/SchibstedGrotesk.woff2"
weight = "400 900"
style = "normal"

[[theme.fontFaces]]
family = "JetBrains Mono"
url = "app/static/fonts/JetBrainsMono.woff2"
weight = "100 800"
style = "normal"

[theme.sidebar]
backgroundColor = "#0B1524"
secondaryBackgroundColor = "#13213A"
borderColor = "#1E2D45"

[server]
maxUploadSize = 200
runOnSave = false
enableStaticServing = true

[browser]
gatherUsageStats = false

[client]
toolbarMode = "minimal"

````

## `ai/__init__.py`

````python

````

## `ai/dataset.py`

````python
"""Generate the labelled password dataset used to train the strength model.

There is no downloaded dataset. Each password comes from a "recipe" that
copies how real people build passwords, and each recipe has a known label:

* Weak: leaked common passwords, name + birth year, keyboard walks
  (qwerty), digits only, single dictionary words, short strings, repeats.
* Medium: word + digits + symbol, leetspeak words (p@ssw0rd style),
  two joined words, 8-10 random lowercase+digit strings.
* Strong: 12-20 random characters from all classes, 4-5 word passphrases,
  long random strings.

Run ``python -m ai.dataset`` to write ``ai/password_dataset.csv`` for inspection.
"""
from __future__ import annotations

import csv
import random
import string
from pathlib import Path

from .vocab import COMMON_PASSWORDS, KEYBOARD_ROWS, LEET, NAMES, WORDS

LABELS = ["Weak", "Medium", "Strong"]
SYMBOLS = "!@#$%^&*?_-+=."


def _rand_str(rng: random.Random, n: int, pool: str) -> str:
    return "".join(rng.choice(pool) for _ in range(n))


def _year(rng: random.Random) -> str:
    return str(rng.randint(1960, 2026))


def weak(rng: random.Random) -> str:
    r = rng.randrange(9)
    if r == 0:
        return rng.choice(COMMON_PASSWORDS)
    if r == 1:
        return rng.choice(COMMON_PASSWORDS) + str(rng.randint(0, 999))
    if r == 2:
        return rng.choice(NAMES) + rng.choice([_year(rng), str(rng.randint(1, 99))])
    if r == 3:  # keyboard walk, sometimes reversed
        row = rng.choice(KEYBOARD_ROWS)
        i = rng.randrange(0, 3)
        w = row[i:i + rng.randint(4, 10)]
        return w[::-1] if rng.random() < 0.2 else w
    if r == 4:
        return _rand_str(rng, rng.randint(4, 8), string.digits)
    if r == 5:
        return rng.choice(WORDS)
    if r == 6:
        return rng.choice(WORDS).capitalize() + rng.choice(["1", "12", "123", "!", "1!"])
    if r == 7:
        return _rand_str(rng, rng.randint(3, 6), string.ascii_letters + string.digits)
    return rng.choice("abcxyz1") * rng.randint(4, 8)


def medium(rng: random.Random) -> str:
    r = rng.randrange(5)
    if r == 0:
        return rng.choice(WORDS).capitalize() + str(rng.randint(10, 9999)) + rng.choice(SYMBOLS)
    if r == 1:
        return rng.choice(WORDS).translate(LEET) + str(rng.randint(10, 999))
    if r == 2:
        return rng.choice(WORDS) + rng.choice(WORDS).capitalize() + str(rng.randint(1, 99))
    if r == 3:
        return _rand_str(rng, rng.randint(8, 10), string.ascii_lowercase + string.digits)
    return rng.choice(NAMES).capitalize() + rng.choice(SYMBOLS) + _year(rng) + rng.choice(SYMBOLS)


def strong(rng: random.Random) -> str:
    r = rng.randrange(4)
    if r == 0:
        return _rand_str(rng, rng.randint(12, 20), string.ascii_letters + string.digits + SYMBOLS)
    if r == 1:
        sep = rng.choice("-_. ")
        words = [rng.choice(WORDS) for _ in range(rng.randint(4, 5))]
        if rng.random() < 0.5:
            words = [w.capitalize() for w in words]
        return sep.join(words) + (str(rng.randint(0, 99)) if rng.random() < 0.5 else "")
    if r == 2:
        return _rand_str(rng, rng.randint(15, 22), string.ascii_lowercase + string.digits)
    return _rand_str(rng, rng.randint(11, 14), string.ascii_letters + string.digits + SYMBOLS)


def synthesize(n_per_class: int = 3000, seed: int = 42) -> tuple[list[str], list[int]]:
    """Return (passwords, labels). A fixed seed makes training reproducible."""
    rng = random.Random(seed)
    X: list[str] = []
    y: list[int] = []
    for label, gen in enumerate((weak, medium, strong)):
        for _ in range(n_per_class):
            X.append(gen(rng))
            y.append(label)
    return X, y


def write_csv(path: Path, n_per_class: int = 3000) -> Path:
    X, y = synthesize(n_per_class)
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["password", "label"])
        w.writerows((p, LABELS[l]) for p, l in zip(X, y))
    return path


if __name__ == "__main__":
    out = write_csv(Path(__file__).resolve().parent / "password_dataset.csv")
    print(f"Wrote {out}")

````

## `ai/features.py`

````python
"""Turn a password into a numeric feature vector the ML model can learn from.

The features are designed to capture HOW attackers guess passwords:
dictionary words, leetspeak, keyboard walks, sequences, years, repeats -
not just "has an uppercase letter".
"""
from __future__ import annotations

import math
import re
from collections import Counter

from .vocab import COMMON_PASSWORDS, KEYBOARD_ROWS, NAMES, UNLEET, WORDS

FEATURE_NAMES = [
    "length", "n_lower", "n_upper", "n_digit", "n_symbol", "n_classes",
    "pool_bits", "shannon_bits", "unique_ratio", "max_repeat_run",
    "sequence_run", "keyboard_run", "dict_word_len", "is_common",
    "has_year", "trailing_digits", "only_first_upper", "dict_coverage",
]

_DICT = {w for w in set(COMMON_PASSWORDS) | set(WORDS) | set(NAMES) if len(w) >= 4}
_COMMON = set(COMMON_PASSWORDS)
_YEAR = re.compile(r"(19[5-9]\d|20[0-4]\d)")


def _pool_size(pw: str) -> int:
    pool = 0
    if any(c.islower() for c in pw): pool += 26
    if any(c.isupper() for c in pw): pool += 26
    if any(c.isdigit() for c in pw): pool += 10
    if any(not c.isalnum() for c in pw): pool += 33
    return max(pool, 1)


def _shannon_bits(pw: str) -> float:
    n = len(pw)
    if n == 0:
        return 0.0
    h = -sum((v / n) * math.log2(v / n) for v in Counter(pw).values())
    return h * n


def _max_repeat_run(pw: str) -> int:
    best = run = 1 if pw else 0
    for a, b in zip(pw, pw[1:]):
        run = run + 1 if a == b else 1
        best = max(best, run)
    return best


def _sequence_run(pw: str) -> int:
    """Longest run like 'abcd', '4321', 'xyz' (step +1 or -1)."""
    s = pw.lower()
    best = 1 if s else 0
    for step in (1, -1):
        run = 1
        for a, b in zip(s, s[1:]):
            run = run + 1 if ord(b) - ord(a) == step and a.isalnum() and b.isalnum() else 1
            best = max(best, run)
    return best


def _keyboard_run(pw: str) -> int:
    """Longest substring (>=3) found along a keyboard row, either direction."""
    s = pw.lower()
    best = 0
    for row in KEYBOARD_ROWS:
        for r in (row, row[::-1]):
            for L in range(len(s), 2, -1):
                if L <= best:
                    break
                if any(s[i:i + L] in r for i in range(len(s) - L + 1)):
                    best = L
                    break
    return best


def normalize(pw: str) -> str:
    return pw.lower().translate(UNLEET)


def _dict_word_len(pw: str) -> int:
    """Length of the longest dictionary word hidden inside (after undoing leetspeak)."""
    s = normalize(pw)
    best = 0
    for i in range(len(s)):
        for j in range(i + 4, len(s) + 1):
            if j - i > best and s[i:j] in _DICT:
                best = j - i
    return best


def dict_segments(pw: str) -> list[str]:
    """Greedy left-to-right longest-match of dictionary words (len >= 4)."""
    s = normalize(pw)
    found, i = [], 0
    while i < len(s):
        for j in range(len(s), i + 3, -1):
            if s[i:j] in _DICT:
                found.append(s[i:j]); i = j; break
        else:
            i += 1
    return found


def is_common(pw: str) -> bool:
    core = re.sub(r"[\d!@#$%^&*._-]+$", "", normalize(pw))  # strip trailing digits/symbols
    return pw.lower() in _COMMON or normalize(pw) in _COMMON or (len(core) >= 4 and core in _COMMON)


def extract(pw: str) -> dict[str, float]:
    pw = pw or ""
    n = len(pw)
    lower = sum(c.islower() for c in pw)
    upper = sum(c.isupper() for c in pw)
    digit = sum(c.isdigit() for c in pw)
    symbol = n - lower - upper - digit
    m = re.search(r"\d+$", pw)
    segs = dict_segments(pw)
    return {
        "length": n,
        "n_lower": lower,
        "n_upper": upper,
        "n_digit": digit,
        "n_symbol": symbol,
        "n_classes": sum(x > 0 for x in (lower, upper, digit, symbol)),
        "pool_bits": n * math.log2(_pool_size(pw)) if n else 0.0,
        "shannon_bits": _shannon_bits(pw),
        "unique_ratio": len(set(pw)) / n if n else 0.0,
        "max_repeat_run": _max_repeat_run(pw),
        "sequence_run": _sequence_run(pw),
        "keyboard_run": _keyboard_run(pw),
        "dict_word_len": _dict_word_len(pw),
        "is_common": float(is_common(pw)),
        "has_year": float(bool(_YEAR.search(pw))),
        "trailing_digits": len(m.group()) if m else 0,
        "only_first_upper": float(upper == 1 and n > 0 and pw[0].isupper()),
        "dict_coverage": sum(map(len, segs)) / n if n else 0.0,
        "_dict_words": len(segs),  # helper for the estimator, not a model feature
    }


def vector(pw: str) -> list[float]:
    f = extract(pw)
    return [f[k] for k in FEATURE_NAMES]


def estimate_guess_bits(f: dict[str, float]) -> float:
    """Rough attacker-aware entropy: start from the brute-force pool size and
    subtract what predictable patterns give away. Not a precise measure."""
    if f["is_common"]:
        return 10.0  # in the first ~1,000 guesses of any wordlist
    per_char = f["pool_bits"] / f["length"] if f["length"] else 0
    covered = f["dict_coverage"] * f["length"]
    # chars inside dictionary words are worth ~14 bits PER WORD (16k-word list),
    # the remaining chars are worth a brute-force character each.
    bits = (f["length"] - covered) * per_char + f["_dict_words"] * 14
    bits = min(bits, f["shannon_bits"] * 1.6 + 4 + f["_dict_words"] * 14)
    bits -= max(0, f["keyboard_run"] - 2) * 3.5
    bits -= max(0, f["sequence_run"] - 2) * 3.5
    bits -= max(0, f["max_repeat_run"] - 1) * 3
    bits -= 6 if f["has_year"] else 0
    return max(bits, 1.0)


def crack_time_label(bits: float, guesses_per_sec: float = 1e10) -> str:
    """Offline attack on a fast hash with a GPU rig (~10 billion guesses/s)."""
    seconds = (2 ** bits) / 2 / guesses_per_sec  # on average half the space is searched
    for unit, size in (("centuries", 3.15e9), ("years", 3.15e7), ("days", 86400),
                       ("hours", 3600), ("minutes", 60), ("seconds", 1)):
        if seconds >= size:
            v = seconds / size
            return "longer than the age of the universe" if unit == "centuries" and v > 1e8 else f"~{v:,.0f} {unit}"
    return "instantly"


def suggestions(pw: str, f: dict[str, float]) -> list[str]:
    tips = []
    if f["is_common"]:
        tips.append("This is (or is built on) a well-known leaked password. Attackers try it first.")
    if f["length"] < 12:
        tips.append("Make it at least 12-14 characters; length matters more than complexity.")
    if f["n_classes"] < 3:
        tips.append("Mix character types (upper, lower, digits, symbols).")
    if f["dict_word_len"] >= 4:
        tips.append("It contains a dictionary word or name; leetspeak like '@' for 'a' does not hide it.")
    if f["keyboard_run"] >= 4:
        tips.append("Avoid keyboard walks like 'qwerty' or 'asdf'.")
    if f["sequence_run"] >= 3:
        tips.append("Avoid sequences like 'abc' or '123'.")
    if f["has_year"]:
        tips.append("Years (birth year, current year) are among the first things attackers append.")
    if f["max_repeat_run"] >= 3:
        tips.append("Avoid repeating the same character.")
    if f["only_first_upper"] and f["trailing_digits"]:
        tips.append("'Capital first + digits at the end' is the most predictable pattern there is.")
    if not tips:
        tips.append("Looks good. Store it in a password manager and enable MFA where possible.")
    return tips

````

## `ai/phishing.py`

````python
"""Suspicious-message classifier: Legitimate / Spam / Phishing.

* A template engine synthesizes a labelled corpus (fictional brands only).
* Text is pre-processed so URLs become tokens the model can learn from
  (``__url__``, ``__ipurl__``, ``__shorturl__``, ``__money__`` ...).
* TF-IDF (word 1-2 grams) + multinomial Logistic Regression.
* Explanations: the words that pushed the score most toward the predicted
  class (coefficient x TF-IDF weight), plus rule-based red flags shown next
  to the ML result so the user sees *why*.

Limitation (stated in the report): synthetic training data is cleaner than
real email, so real-world accuracy will be lower than the held-out score.
"""
from __future__ import annotations

import random
import re
from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

LABELS = ["Legitimate", "Spam", "Phishing"]
MODEL_PATH = Path(__file__).resolve().parent / "phishing_model.joblib"
MAX_CHARS = 20_000

BRANDS = ["NileBank", "ParcelGo", "CloudMailr", "PayFastr", "StreamBox", "ShopNest", "TeleWave", "UniPortal"]
NAMES = ["Omar", "Sara", "Karim", "Mona", "Youssef", "Laila", "Adam", "Nour", "Dr. Hassan", "the team"]

_URL = re.compile(r"(https?://[^\s]+|www\.[^\s]+)", re.I)
_IP_URL = re.compile(r"https?://\d{1,3}(\.\d{1,3}){3}", re.I)
_SHORT = re.compile(r"(bit\.ly|tinyurl|t\.co|goo\.gl|is\.gd|cutt\.ly|rb\.gy)/", re.I)
_MONEY = re.compile(r"(\$|usd|egp|€|£)\s?\d[\d,.]*|\d[\d,.]*\s?(\$|usd|egp|dollars|pounds)", re.I)


def preprocess(text: str) -> str:
    t = text or ""
    t = _IP_URL.sub(" __ipurl__ ", t)
    t = _SHORT.sub(" __shorturl__ ", t)
    t = _URL.sub(" __url__ ", t)
    t = _MONEY.sub(" __money__ ", t)
    t = re.sub(r"\b\d{4,}\b", " __number__ ", t)
    return t.lower()


# --------------------------------------------------------------------------
# Rule-based red flags (shown alongside ML; also used in tests)
# --------------------------------------------------------------------------
RED_FLAGS = {
    "Urgency / threat": r"\b(urgent|immediately|within 24 hours|suspend\w*|locked|final notice|act now|expire\w*)\b",
    "Asks for credentials": r"\b(password|verify your (account|identity)|login details|pin|otp|cvv|ssn|card number)\b",
    "Prize / money bait": r"\b(winner|won|prize|lottery|reward|free gift|claim)\b",
    "Generic greeting": r"\b(dear (customer|user|client|member|account holder))\b",
    "Payment / invoice pressure": r"\b(overdue|unpaid invoice|payment failed|billing problem|refund pending)\b",
}


def red_flags(text: str) -> list[str]:
    t = text or ""
    found = [name for name, pat in RED_FLAGS.items() if re.search(pat, t, re.I)]
    if _IP_URL.search(t):
        found.append("Link points to a raw IP address")
    if _SHORT.search(t):
        found.append("Shortened link hides the real destination")
    for url in _URL.findall(t):
        host = re.sub(r"^https?://", "", url, flags=re.I).split("/")[0].lower()
        if host.count("-") >= 2 or any(b.lower() in host and not host.endswith(b.lower() + ".com") for b in BRANDS):
            found.append(f"Look-alike domain: {host}")
            break
    letters = [c for c in t if c.isalpha()]
    if letters and sum(c.isupper() for c in letters) / len(letters) > 0.4 and len(letters) > 20:
        found.append("Excessive CAPITALS")
    if t.count("!") >= 3:
        found.append("Many exclamation marks")
    return found


# --------------------------------------------------------------------------
# Synthetic corpus
# --------------------------------------------------------------------------
LEGIT = [
    "Hi {name}, are we still meeting {day} at {time} to review the {topic} slides?",
    "Your {brand} order #{num} has shipped and should arrive on {day}. Track it in the app.",
    "Reminder: the {topic} lecture moved to room {room} on {day}.",
    "Thanks for your payment of {money}. Your receipt is attached for your records.",
    "Can you send me the latest version of the {topic} report before {day}?",
    "{name} shared a document with you: {topic} notes. Open it from your {brand} drive.",
    "Your {brand} password was changed on {day}. If this was you, no action is needed.",
    "Lunch {day}? I found a nice place near the campus.",
    "The {topic} assignment deadline is {day} at {time}. Submit through the university portal.",
    "Meeting notes from today are in the shared folder. Let me know if I missed anything, {name}.",
    "Happy birthday {name}! Hope you have a great {day}.",
    "Your monthly {brand} statement is ready. Sign in to the official app to view it.",
    "We updated our privacy policy. You can read the summary on our website.",
    "Hey, I pushed the fix for the {topic} bug, can you review the pull request?",
    "Your appointment with {name} is confirmed for {day} at {time}.",
]
SPAM = [
    "CONGRATULATIONS!!! You are today's lucky winner of {money}! Claim your prize now at {url}",
    "Lose 10kg in 7 days with this one weird trick! Order now: {url}",
    "Limited offer!!! Buy 1 get 3 FREE. Only today. Visit {url}",
    "You have been selected for a free gift card worth {money}. Reply YES to claim.",
    "Earn {money} per week working from home, no experience needed! Join at {url}",
    "Hot singles in your area want to meet you! Click {url}",
    "Cheap watches, bags and phones at 90% off!!! Shop {url}",
    "FINAL CHANCE to win a brand new iPhone! Enter the lottery at {url}",
    "Make money fast with crypto, guaranteed 500% returns! Start now {url}",
    "Exclusive deal just for you: {money} cashback on every purchase! {url}",
    "You WON! Free vacation for two. Call now to claim your reward!",
    "Best prices on vitamins and supplements. Free shipping!!! {url}",
]
PHISH = [
    "Dear customer, your {brand} account has been suspended due to unusual activity. Verify your account within 24 hours: {badurl}",
    "Your {brand} password expires today. Login immediately to keep access: {badurl}",
    "URGENT: we could not deliver your {brand} parcel. Pay the {money} customs fee here: {badurl}",
    "Security alert: someone tried to sign in to your {brand} account. Confirm your identity at {badurl}",
    "Your payment failed. Update your card number and CVV to avoid service interruption: {badurl}",
    "Dear user, your mailbox is full. Re-validate your login details at {badurl} or it will be locked.",
    "{brand} refund pending: {money}. Enter your bank details to receive it: {badurl}",
    "Final notice: unpaid invoice #{num}. Download the attached invoice and enable macros to view.",
    "IT department: we are upgrading accounts. Reply with your username and password to avoid suspension.",
    "Your {brand} account will be closed. Click {badurl} and enter your OTP to cancel the request.",
    "We noticed a billing problem with your {brand} subscription. Verify your payment information: {badurl}",
    "Dear account holder, confirm your PIN and card number at {badurl} to unlock your account.",
]


def _fill(tpl: str, rng: random.Random) -> str:
    brand = rng.choice(BRANDS)
    bad = rng.choice([
        f"http://{brand.lower()}-secure-login.{rng.choice(['xyz', 'top', 'info', 'net'])}/verify",
        f"http://{rng.randint(11, 223)}.{rng.randint(0, 255)}.{rng.randint(0, 255)}.{rng.randint(1, 254)}/{brand.lower()}/login",
        f"https://bit.ly/{''.join(rng.choice('abcdefghjkmnpqrstuvwxyz23456789') for _ in range(6))}",
        f"http://{brand.lower()}.account-verify-{rng.randint(10, 99)}.com/signin",
    ])
    return tpl.format(
        name=rng.choice(NAMES), brand=brand, day=rng.choice(["Monday", "Tuesday", "Thursday", "tomorrow", "Sunday"]),
        time=rng.choice(["10:00", "2 pm", "13:30", "9 am"]),
        topic=rng.choice(["cryptography", "network security", "AI", "database", "budget", "project"]),
        room=rng.randint(100, 420), num=rng.randint(10000, 99999),
        money=rng.choice(["$50", "$1,000", "EGP 250", "500 USD", "$9.99", "£2,500"]),
        url=f"http://{rng.choice(['deals', 'win', 'offer', 'promo'])}{rng.randint(1, 99)}.{rng.choice(['shop', 'biz', 'click'])}",
        badurl=bad,
    )


def _mutate(text: str, rng: random.Random) -> str:
    """Light noise so the model does not memorize exact templates."""
    if rng.random() < 0.3:
        text = text.replace(".", "!" if rng.random() < 0.5 else ".")
    if rng.random() < 0.2:
        text = text.upper() if rng.random() < 0.3 else text.lower()
    if rng.random() < 0.3:
        text = rng.choice(["", "Hello, ", "Hi, ", "FYI: ", "Re: "]) + text
    return text


def synthesize(n_per_class: int = 1200, seed: int = 7) -> tuple[list[str], list[int]]:
    rng = random.Random(seed)
    X, y = [], []
    for label, bank in enumerate((LEGIT, SPAM, PHISH)):
        for _ in range(n_per_class):
            X.append(_mutate(_fill(rng.choice(bank), rng), rng)); y.append(label)
    return X, y


# --------------------------------------------------------------------------
# Train / load / predict
# --------------------------------------------------------------------------
@dataclass
class MsgTrainReport:
    accuracy: float
    report: dict
    confusion: list[list[int]]
    n_train: int
    n_test: int


def _pipeline() -> Pipeline:
    return Pipeline([
        ("tfidf", TfidfVectorizer(preprocessor=preprocess, ngram_range=(1, 2), min_df=2,
                                  sublinear_tf=True, token_pattern=r"(?u)\b[\w_]{2,}\b")),
        ("clf", LogisticRegression(max_iter=2000, C=4.0)),
    ])


def train(save: bool = True) -> tuple[Pipeline, MsgTrainReport]:
    X, y = synthesize()
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=7, stratify=y)
    pipe = _pipeline().fit(Xtr, ytr)
    pred = pipe.predict(Xte)
    rep = MsgTrainReport(float(accuracy_score(yte, pred)),
                         classification_report(yte, pred, target_names=LABELS, output_dict=True),
                         confusion_matrix(yte, pred).tolist(), len(Xtr), len(Xte))
    if save:
        MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({"model": pipe, "report": rep, "sklearn": sklearn.__version__}, MODEL_PATH)
    return pipe, rep


def load_or_train() -> tuple[Pipeline, MsgTrainReport]:
    if MODEL_PATH.exists():
        try:
            b = joblib.load(MODEL_PATH)
            if b.get("sklearn") == sklearn.__version__:
                return b["model"], b["report"]
        except Exception:
            pass
    return train()


@dataclass
class MsgVerdict:
    label: str
    probabilities: dict[str, float]
    top_terms: list[tuple[str, float]]
    flags: list[str]
    risk_score: int  # 0-100, combines ML probability and red flags
    final: str       # ML label, or "Suspicious (rule override)"


HIGH_SEVERITY = ("Link points to a raw IP address", "Asks for credentials", "Look-alike domain",
                 "Shortened link hides the real destination")


def classify(text: str, pipe: Pipeline) -> MsgVerdict:
    if not text or not text.strip():
        raise ValueError("Paste a message to analyse.")
    if len(text) > MAX_CHARS:
        raise ValueError(f"Message is longer than {MAX_CHARS:,} characters.")
    proba = pipe.predict_proba([text])[0]
    idx = int(np.argmax(proba))
    vec, clf = pipe.named_steps["tfidf"], pipe.named_steps["clf"]
    x = vec.transform([text])
    contrib = x.multiply(clf.coef_[idx]).tocsr()
    names = vec.get_feature_names_out()
    pairs = sorted(((names[j], float(v)) for j, v in zip(contrib.indices, contrib.data) if v > 0),
                   key=lambda kv: -kv[1])[:8]
    flags = red_flags(text)
    severe = [f for f in flags if f.startswith(HIGH_SEVERITY)]
    risk = round(100 * (proba[1] * 0.5 + proba[2])) + 5 * len(flags) + 20 * len(severe)
    final = LABELS[idx]
    if final == "Legitimate" and severe:
        final = "Suspicious (rule override)"  # defence in depth: ML + rules
    return MsgVerdict(LABELS[idx], {LABELS[i]: float(p) for i, p in enumerate(proba)},
                      pairs, flags, int(min(100, risk)), final)


# --------------------------------------------------------------------------
# Honest evaluation: hand-written messages that are NOT from the templates
# --------------------------------------------------------------------------
REALISTIC_EVAL: list[tuple[str, int]] = [
    ("Can you share the slides from yesterday's class? I missed the second half.", 0),
    ("Your package from ShopNest was delivered to the front desk at 3:12 pm.", 0),
    ("Team, standup is cancelled today. Post your updates in the channel instead.", 0),
    ("Dad said dinner is at 8, don't be late this time", 0),
    ("Your exam results are now available on the official university website.", 0),
    ("Thanks for applying! We'll review your CV and get back to you next week.", 0),
    ("The library will close early on Thursday for maintenance.", 0),
    ("I've attached the signed contract. Let me know if anything needs changing.", 0),
    ("MEGA SALE: everything 70% off this weekend only, shop now at http://megasale.biz", 1),
    ("Get rich quick! Our trading bot made members $3,000 last week. Join free!", 1),
    ("You've been chosen to receive a FREE cruise. Text YES to claim your spot!!", 1),
    ("Cheap followers and likes for your Instagram, 10k for only $5 http://boost.click", 1),
    ("Congrats! You are our 1,000,000th visitor and won a prize. Claim it now!", 1),
    ("Miracle cream removes wrinkles overnight, order today and get 2 free", 1),
    ("Your NileBank card has been temporarily blocked. Verify your identity at http://nilebank-help-desk.top/secure", 2),
    ("We were unable to process your TeleWave bill. Update your payment information immediately or service will be cut.", 2),
    ("Microsoft 365: your password expires in 2 hours. Keep the same password here: http://bit.ly/x7Kq2", 2),
    ("HR: please review the attached salary adjustment and log in with your email password to view it.", 2),
    ("ParcelGo: your shipment is on hold, a small fee of EGP 35 is required http://45.12.88.9/pay", 2),
    ("Unusual sign-in detected from Russia. If this wasn't you, confirm your account details now.", 2),
    ("Your account will be deleted within 24 hours unless you verify your login details.", 2),
    ("Apple ID locked for security reasons. Unlock it at http://appleid-verify-secure.info", 2),
]


def evaluate_realistic(pipe: Pipeline) -> dict:
    texts = [t for t, _ in REALISTIC_EVAL]
    y = [l for _, l in REALISTIC_EVAL]
    pred = pipe.predict(texts)
    return {"accuracy": float(accuracy_score(y, pred)),
            "confusion": confusion_matrix(y, pred, labels=[0, 1, 2]).tolist(),
            "rows": [{"message": t, "expected": LABELS[a], "predicted": LABELS[b], "ok": a == b}
                     for t, a, b in zip(texts, y, pred)]}

````

## `ai/predictor.py`

````python
"""Load the trained model and analyse passwords for the GUI.

Security note: joblib files are pickles, and loading a pickle can run code.
We therefore only load ``ai/model.joblib`` that ships with (or is trained by)
this project, never a user-uploaded file. If the file is missing, corrupted,
or was saved by a different scikit-learn version, we retrain (about 3 s).
"""
from __future__ import annotations

import secrets
import string
from dataclasses import dataclass

import joblib
import numpy as np
import sklearn
from sklearn.ensemble import RandomForestClassifier

from . import features as pf
from .dataset import LABELS, SYMBOLS
from .train_model import MODEL_PATH, TrainReport, rule_based, train
from .vocab import WORDS

MAX_LEN = 128


def load_model() -> tuple[RandomForestClassifier, TrainReport]:
    if MODEL_PATH.exists():
        try:
            bundle = joblib.load(MODEL_PATH)
            if bundle.get("sklearn") == sklearn.__version__ and bundle.get("features") == pf.FEATURE_NAMES:
                return bundle["model"], bundle["report"]
        except Exception:  # corrupted or incompatible file -> retrain below
            pass
    return train()


@dataclass
class Verdict:
    label: str
    confidence: float
    probabilities: dict[str, float]
    features: dict[str, float]
    guess_bits: float
    crack_time: str
    tips: list[str]
    baseline_label: str

    @property
    def is_weak(self) -> bool:
        return self.label == "Weak"


def analyze(pw: str, model: RandomForestClassifier) -> Verdict:
    if not pw:
        raise ValueError("Enter a password to analyse.")
    if len(pw) > MAX_LEN:
        raise ValueError(f"Passwords longer than {MAX_LEN} characters are not analysed.")
    f = pf.extract(pw)
    proba = model.predict_proba(np.array([[f[k] for k in pf.FEATURE_NAMES]]))[0]
    idx = int(np.argmax(proba))
    bits = pf.estimate_guess_bits(f)
    return Verdict(
        label=LABELS[idx], confidence=float(proba[idx]),
        probabilities={LABELS[i]: float(p) for i, p in enumerate(proba)},
        features={k: f[k] for k in pf.FEATURE_NAMES}, guess_bits=bits,
        crack_time=pf.crack_time_label(bits), tips=pf.suggestions(pw, f),
        baseline_label=LABELS[rule_based(pw)],
    )


def generate_password(length: int = 16) -> str:
    """Cryptographically secure password using `secrets` (not `random`)."""
    if not 8 <= length <= 64:
        raise ValueError("Length must be 8-64.")
    pool = string.ascii_letters + string.digits + SYMBOLS
    while True:
        pw = "".join(secrets.choice(pool) for _ in range(length))
        if pf.extract(pw)["n_classes"] == 4:
            return pw


def generate_passphrase(words: int = 5, sep: str = "-") -> str:
    if not 3 <= words <= 10:
        raise ValueError("Use 3-10 words.")
    return sep.join(secrets.choice(WORDS) for _ in range(words)) + sep + str(secrets.randbelow(100))

````

## `ai/train_model.py`

````python
"""Train the password-strength model and save it to ``ai/model.joblib``.

Usage (from the project root)::

    python -m ai.train_model

Steps
1. Generate 9,000 labelled passwords (``ai.dataset``).
2. Convert each to 18 numeric features (``ai.features``).
3. Split 75% train / 25% test, stratified so each class is balanced.
4. Fit a RandomForest (200 trees). Random forests handle mixed-scale features
   without normalisation and expose feature importances we can explain.
5. Report accuracy, precision/recall/F1, confusion matrix, and compare with a
   simple "length + character classes" rule that many websites use.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np
import sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

from . import features as pf
from .dataset import LABELS, synthesize

MODEL_PATH = Path(__file__).resolve().parent / "model.joblib"


@dataclass
class TrainReport:
    accuracy: float
    baseline_accuracy: float
    report: dict
    confusion: list[list[int]]
    n_train: int
    n_test: int
    importances: dict[str, float]


def rule_based(pw: str) -> int:
    """Typical website rule: >= 12 chars & 3 classes = Strong, >= 8 & 2 = Medium."""
    f = pf.extract(pw)
    if f["length"] >= 12 and f["n_classes"] >= 3:
        return 2
    if f["length"] >= 8 and f["n_classes"] >= 2:
        return 1
    return 0


def train(n_per_class: int = 3000, seed: int = 42, path: Path | None = MODEL_PATH
          ) -> tuple[RandomForestClassifier, TrainReport]:
    pwds, labels = synthesize(n_per_class, seed)
    X = np.array([pf.vector(p) for p in pwds])
    y = np.array(labels)
    Xtr, Xte, ytr, yte, _, pte = train_test_split(
        X, y, pwds, test_size=0.25, random_state=seed, stratify=y)

    model = RandomForestClassifier(n_estimators=200, max_depth=14, min_samples_leaf=2,
                                   class_weight="balanced", random_state=seed, n_jobs=-1)
    model.fit(Xtr, ytr)
    pred = model.predict(Xte)
    baseline = np.array([rule_based(p) for p in pte])

    rep = TrainReport(
        accuracy=float(accuracy_score(yte, pred)),
        baseline_accuracy=float(accuracy_score(yte, baseline)),
        report=classification_report(yte, pred, target_names=LABELS, output_dict=True),
        confusion=confusion_matrix(yte, pred).tolist(),
        n_train=len(ytr), n_test=len(yte),
        importances=dict(sorted(zip(pf.FEATURE_NAMES, model.feature_importances_.round(4).tolist()),
                                key=lambda kv: -kv[1])),
    )
    if path is not None:
        joblib.dump({"model": model, "report": rep, "sklearn": sklearn.__version__,
                     "features": pf.FEATURE_NAMES}, path)
    return model, rep


def main() -> None:
    _, rep = train()
    print(f"Saved model to {MODEL_PATH}")
    print(f"Train/test: {rep.n_train}/{rep.n_test}")
    print(f"ML accuracy:       {rep.accuracy:.4f}")
    print(f"Rule baseline acc: {rep.baseline_accuracy:.4f}")
    for name in LABELS:
        r = rep.report[name]
        print(f"  {name:7} precision={r['precision']:.3f} recall={r['recall']:.3f} f1={r['f1-score']:.3f}")
    print("Confusion matrix (rows = true, cols = predicted):")
    for name, row in zip(LABELS, rep.confusion):
        print(f"  {name:7} {row}")
    print("Top features:", list(rep.importances.items())[:5])


if __name__ == "__main__":
    main()

````

## `ai/vocab.py`

````python
"""Small built-in vocabularies used by the synthetic data generators and by
feature extraction. Written for this project; no external datasets needed."""

COMMON_PASSWORDS = """
123456 password 123456789 12345678 12345 qwerty 1234567 111111 123123 abc123
password1 1234 iloveyou 000000 qwerty123 dragon monkey letmein football baseball
sunshine princess welcome shadow superman michael master hello freedom whatever
trustno1 batman login admin admin123 passw0rd starwars cheese computer jordan
pokemon soccer hockey killer charlie ashley nicole jessica pepper zxcvbn asdfgh
qazwsx 654321 987654321 666666 121212 7777777 secret summer winter spring
flower hunter ranger buster thomas tigger robert daniel matrix mustang access
internet samsung google apple lovely hottie love angel bailey family
""".split()

WORDS = """
apple river stone cloud tiger eagle forest ocean silver golden planet rocket
coffee pizza mango lemon orange banana purple yellow summer winter castle dragon
falcon garden harbor island jungle kitten ladder marble needle oyster pepper
quartz rabbit saddle tunnel umbrella velvet walnut zebra anchor breeze candle
desert ember feather glacier hammer igloo jasmine kettle lantern meadow nectar
orchid pebble quiver raven shadow thunder violet willow canyon copper crystal
dolphin engine fabric galaxy helmet ivory jacket koala lagoon mirror nutmeg
olive parrot puzzle radar salmon tablet unicorn vapor wizard yogurt bridge
cairo nile pharaoh desert pyramid sphinx delta luxor aswan giza alex
""".split()

NAMES = """
ahmed mohamed omar ali sara mona nour youssef mariam hana karim adam laila
john mike david sarah emma olivia james lucas sophia mia noah liam anna
""".split()

KEYBOARD_ROWS = ["qwertyuiop", "asdfghjkl", "zxcvbnm", "1234567890"]

LEET = str.maketrans({"a": "@", "e": "3", "i": "1", "o": "0", "s": "$", "t": "7"})
UNLEET = str.maketrans({"@": "a", "4": "a", "3": "e", "1": "i", "!": "i", "0": "o", "$": "s", "5": "s", "7": "t"})

````

## `assets/logo.svg`

````xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 250 48" width="250" height="48">
  <g fill="none" stroke="#C9A35B" stroke-width="0.7" stroke-opacity="0.75">
    <circle cx="24" cy="24" r="21"/>
    <circle cx="24" cy="24" r="18.5" stroke-dasharray="1.2 1.6"/>
  </g>
  <path d="M24 9 L35 13.5 V22 C35 29.5 30.4 35 24 37.5 C17.6 35 13 29.5 13 22 V13.5 Z" fill="#0F1B2D" stroke="#C9A35B" stroke-width="1.8"/>
  <path d="M20.2 23 V20 a3.8 3.8 0 0 1 7.6 0 V23" fill="none" stroke="#C9A35B" stroke-width="1.8"/>
  <rect x="18.2" y="23" width="11.6" height="8.6" rx="1.4" fill="#C9A35B"/>
  <circle cx="24" cy="26.8" r="1.3" fill="#0F1B2D"/>
  <text x="56" y="31.5" font-family="Schibsted Grotesk, Segoe UI, Helvetica, Arial, sans-serif" font-size="21" font-weight="700" letter-spacing="-0.6" fill="#EDE6D6">CryptoShield</text>
</svg>

````

## `assets/mark.svg`

````xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="48" height="48">
  <g fill="none" stroke="#C9A35B" stroke-width="0.7" stroke-opacity="0.75">
    <circle cx="24" cy="24" r="21"/>
    <circle cx="24" cy="24" r="18.5" stroke-dasharray="1.2 1.6"/>
  </g>
  <path d="M24 9 L35 13.5 V22 C35 29.5 30.4 35 24 37.5 C17.6 35 13 29.5 13 22 V13.5 Z" fill="#0F1B2D" stroke="#C9A35B" stroke-width="1.8"/>
  <path d="M20.2 23 V20 a3.8 3.8 0 0 1 7.6 0 V23" fill="none" stroke="#C9A35B" stroke-width="1.8"/>
  <rect x="18.2" y="23" width="11.6" height="8.6" rx="1.4" fill="#C9A35B"/>
  <circle cx="24" cy="26.8" r="1.3" fill="#0F1B2D"/>
</svg>

````

## `core/__init__.py`

````python

````

## `core/aes_module.py`

````python
"""AES-256-GCM with a password-derived key.

Container format ("CSH1"), all integers big-endian::

    magic   4 bytes   b"CSH1"
    iters   4 bytes   PBKDF2 iteration count
    salt   16 bytes   random per encryption
    nonce  12 bytes   random per encryption (GCM IV)
    body    N bytes   ciphertext || 16-byte GCM tag

The 36-byte header is passed to GCM as Associated Data (AAD), so changing the
iteration count, salt or nonce is detected exactly like changing the
ciphertext. Text mode wraps the container in Base64.

Why these choices
* AES-256-GCM: authenticated encryption -> confidentiality + integrity.
* PBKDF2-HMAC-SHA256, 600,000 iterations: OWASP 2023 minimum for this PRF;
  slows down offline password guessing.
* Random 16-byte salt: the same password gives a different key every time,
  defeating precomputed (rainbow) tables.
* Random 96-bit nonce: GCM must never reuse a (key, nonce) pair. A fresh salt
  already gives a fresh key, and the nonce is random too.
"""
from __future__ import annotations

import base64
import binascii
import os
import struct
from dataclasses import dataclass

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from .errors import IntegrityError, InvalidInputError, InvalidKeyError

MAGIC = b"CSH1"
SALT_LEN = 16
NONCE_LEN = 12
TAG_LEN = 16
KEY_LEN = 32  # 256-bit
DEFAULT_ITERATIONS = 600_000
MIN_ITERATIONS = 100_000       # refuse weaker files (downgrade protection)
MAX_ITERATIONS = 10_000_000    # refuse absurd values (DoS protection)
HEADER_LEN = len(MAGIC) + 4 + SALT_LEN + NONCE_LEN
MAX_FILE_BYTES = 200 * 1024 * 1024  # 200 MB GUI limit


@dataclass
class SealInfo:
    """Metadata shown in the GUI to explain what was produced."""
    iterations: int
    salt_hex: str
    nonce_hex: str
    key_hex_preview: str  # first 8 bytes only - for teaching, never the full key
    plaintext_len: int
    container_len: int


def derive_key(password: str, salt: bytes, iterations: int = DEFAULT_ITERATIONS) -> bytes:
    if not isinstance(password, str) or password == "":
        raise InvalidKeyError("Password must not be empty.")
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=KEY_LEN, salt=salt, iterations=iterations)
    return kdf.derive(password.encode("utf-8"))


def encrypt_bytes(data: bytes, password: str, iterations: int = DEFAULT_ITERATIONS) -> tuple[bytes, SealInfo]:
    if not isinstance(data, (bytes, bytearray)):
        raise InvalidInputError("Data must be bytes.")
    if len(data) > MAX_FILE_BYTES:
        raise InvalidInputError("File is larger than the 200 MB limit.")
    if not (MIN_ITERATIONS <= iterations <= MAX_ITERATIONS):
        raise InvalidKeyError(f"Iterations must be between {MIN_ITERATIONS:,} and {MAX_ITERATIONS:,}.")
    salt = os.urandom(SALT_LEN)
    nonce = os.urandom(NONCE_LEN)
    key = derive_key(password, salt, iterations)
    header = MAGIC + struct.pack(">I", iterations) + salt + nonce
    body = AESGCM(key).encrypt(nonce, bytes(data), header)
    blob = header + body
    info = SealInfo(iterations, salt.hex(), nonce.hex(), key[:8].hex() + "...", len(data), len(blob))
    return blob, info


def parse_header(blob: bytes) -> tuple[int, bytes, bytes, bytes, bytes]:
    """Return (iterations, salt, nonce, header, body) or raise InvalidInputError."""
    if len(blob) < HEADER_LEN + TAG_LEN:
        raise InvalidInputError("Data is too short to be a CryptoShield container.")
    if blob[:4] != MAGIC:
        raise InvalidInputError("Not a CryptoShield container (bad magic bytes).")
    (iterations,) = struct.unpack(">I", blob[4:8])
    if not (MIN_ITERATIONS <= iterations <= MAX_ITERATIONS):
        raise InvalidInputError("Container header has an invalid iteration count (corrupted or tampered).")
    salt = blob[8:8 + SALT_LEN]
    nonce = blob[8 + SALT_LEN:HEADER_LEN]
    return iterations, salt, nonce, blob[:HEADER_LEN], blob[HEADER_LEN:]


def decrypt_bytes(blob: bytes, password: str) -> bytes:
    iterations, salt, nonce, header, body = parse_header(bytes(blob))
    key = derive_key(password, salt, iterations)
    try:
        return AESGCM(key).decrypt(nonce, body, header)
    except InvalidTag:
        # GCM cannot tell *which* problem happened - by design. Do not guess.
        raise IntegrityError(
            "Authentication failed: the password is wrong OR the data was modified. "
            "Nothing was decrypted."
        ) from None


# ---- text helpers --------------------------------------------------------
def encrypt_text(plaintext: str, password: str, iterations: int = DEFAULT_ITERATIONS) -> tuple[str, SealInfo]:
    if plaintext is None or plaintext == "":
        raise InvalidInputError("Plaintext is empty.")
    blob, info = encrypt_bytes(plaintext.encode("utf-8"), password, iterations)
    return base64.b64encode(blob).decode("ascii"), info


def decrypt_text(token: str, password: str) -> str:
    if not token or not token.strip():
        raise InvalidInputError("Ciphertext is empty.")
    try:
        blob = base64.b64decode("".join(token.split()), validate=True)
    except (binascii.Error, ValueError):
        raise InvalidInputError("Ciphertext is not valid Base64.") from None
    data = decrypt_bytes(blob, password)
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        raise InvalidInputError("Decrypted data is binary, not text. Use file mode.") from None

````

## `core/benchmark.py`

````python
"""Performance measurements for the Performance page.

Every algorithm is timed on the same inputs (1 KB, 100 KB, 1 MB) so the
results can be compared fairly. We report the MEDIAN of several runs because
the median ignores one-off spikes (e.g. the OS scheduling another process).

RSA cannot encrypt 1 MB directly (OAEP limit is 190 bytes for 2048-bit), so
for RSA we time the hybrid scheme real systems use: RSA-OAEP wraps a random
AES key, and AES-GCM encrypts the data.
"""
from __future__ import annotations

import os
import statistics
import time
from typing import Callable

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from . import aes_module, classical, hashing

SIZES = {"1 KB": 1024, "100 KB": 100 * 1024, "1 MB": 1024 * 1024}
_OAEP = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
_PSS = padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH)


def timeit(fn: Callable[[], object], repeat: int = 5) -> float:
    """Median wall-clock time in milliseconds."""
    samples = []
    for _ in range(max(1, repeat)):
        t0 = time.perf_counter()
        fn()
        samples.append((time.perf_counter() - t0) * 1000)
    return statistics.median(samples)


def _row(algorithm: str, label: str, size: int, ms: float) -> dict:
    return {"algorithm": algorithm, "input": label, "bytes": size, "ms": round(ms, 3),
            "MB/s": round((size / 1_048_576) / (ms / 1000), 2) if ms > 0 else float("inf")}


def bench_all(sizes: dict[str, int] | None = None, repeat: int = 3,
              progress: Callable[[float, str], None] | None = None) -> list[dict]:
    """Time every algorithm on every input size. `progress(fraction, text)` is optional."""
    sizes = sizes or SIZES
    aes_key, nonce = AESGCM.generate_key(256), os.urandom(12)
    aes = AESGCM(aes_key)
    rsa_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    rsa_pub = rsa_key.public_key()

    def rsa_hybrid(data: bytes) -> None:
        session = AESGCM.generate_key(256)
        rsa_pub.encrypt(session, _OAEP)
        AESGCM(session).encrypt(nonce, data, None)

    jobs: list[tuple[str, Callable[[bytes, str], Callable[[], object]], bool]] = [
        ("AES-256-GCM encrypt", lambda d, t: (lambda: aes.encrypt(nonce, d, None)), False),
        ("RSA-2048 hybrid encrypt", lambda d, t: (lambda: rsa_hybrid(d)), False),
        ("RSA-2048 PSS sign", lambda d, t: (lambda: rsa_key.sign(d, _PSS, hashes.SHA256())), False),
        ("SHA-256", lambda d, t: (lambda: hashing.hash_bytes(d, "SHA-256")), False),
        ("SHA-512", lambda d, t: (lambda: hashing.hash_bytes(d, "SHA-512")), False),
        ("Caesar (pure Python)", lambda d, t: (lambda: classical.caesar(t, 3)), True),
        ("Vigenere (pure Python)", lambda d, t: (lambda: classical.vigenere(t, "SHIELD")), True),
        ("Playfair (pure Python)", lambda d, t: (lambda: classical.playfair(t, "SHIELD")), True),
    ]
    rows, total, done = [], len(jobs) * len(sizes), 0
    for label, size in sizes.items():
        data = os.urandom(size)
        text = ("the quick brown fox jumps over the lazy dog " * (size // 44 + 1))[:size]
        for name, make, slow in jobs:
            reps = 1 if (slow and size >= 100 * 1024) else repeat  # keep pure-Python runs short
            rows.append(_row(name, label, size, timeit(make(data, text), reps)))
            done += 1
            if progress:
                progress(done / total, f"{name} on {label}")
    return rows


def bench_pbkdf2(iterations: tuple[int, ...] = (100_000, 300_000, 600_000, 1_000_000)) -> list[dict]:
    """Shows the deliberate cost of key derivation: each guess costs the attacker this much too."""
    salt = os.urandom(16)
    return [{"iterations": it, "ms": round(timeit(lambda i=it: aes_module.derive_key("bench", salt, i), 1), 1)}
            for it in iterations]


def bench_rsa_ops(repeat: int = 3) -> list[dict]:
    t0 = time.perf_counter()
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    keygen = (time.perf_counter() - t0) * 1000
    pub, msg = key.public_key(), b"benchmark message"
    ct, sig = pub.encrypt(msg, _OAEP), key.sign(msg, _PSS, hashes.SHA256())
    ops = {
        "Key generation (1 run)": keygen,
        "OAEP encrypt (public key)": timeit(lambda: pub.encrypt(msg, _OAEP), repeat),
        "OAEP decrypt (private key)": timeit(lambda: key.decrypt(ct, _OAEP), repeat),
        "PSS sign (private key)": timeit(lambda: key.sign(msg, _PSS, hashes.SHA256()), repeat),
        "PSS verify (public key)": timeit(lambda: pub.verify(sig, msg, _PSS, hashes.SHA256()), repeat),
    }
    return [{"operation": k, "ms": round(v, 3)} for k, v in ops.items()]

````

## `core/classical.py`

````python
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

````

## `core/cryptanalysis.py`

````python
"""Attacks on the classical ciphers - shows WHY they are insecure.

* Caesar: brute force all 25 keys, rank by chi-squared distance from English.
* Vigenere: estimate key length with the Index of Coincidence (IoC), then
  solve each column as an independent Caesar cipher.
"""
from __future__ import annotations

from collections import Counter
from string import ascii_uppercase as ALPHA

from .classical import caesar, vigenere
from .errors import InvalidInputError

# Relative letter frequencies of English text (percent), A..Z.
ENGLISH_FREQ = [8.17, 1.49, 2.78, 4.25, 12.70, 2.23, 2.02, 6.09, 6.97, 0.15, 0.77, 4.03, 2.41,
                6.75, 7.51, 1.93, 0.10, 5.99, 6.33, 9.06, 2.76, 0.98, 2.36, 0.15, 1.97, 0.07]
ENGLISH_IOC = 0.066
RANDOM_IOC = 1 / 26


def letters_only(text: str) -> str:
    return "".join(c for c in text.upper() if c in ALPHA)


def frequencies(text: str) -> dict[str, float]:
    s = letters_only(text)
    if not s:
        return {c: 0.0 for c in ALPHA}
    cnt = Counter(s)
    return {c: 100 * cnt.get(c, 0) / len(s) for c in ALPHA}


def chi_squared(text: str) -> float:
    s = letters_only(text)
    n = len(s)
    if n == 0:
        return float("inf")
    cnt = Counter(s)
    return sum((cnt.get(c, 0) - n * f / 100) ** 2 / (n * f / 100) for c, f in zip(ALPHA, ENGLISH_FREQ))


def caesar_bruteforce(ciphertext: str) -> list[dict]:
    if len(letters_only(ciphertext)) < 1:
        raise InvalidInputError("Ciphertext has no letters to analyse.")
    rows = []
    for k in range(1, 26):
        pt = caesar(ciphertext, k, decrypt=True).output
        rows.append({"shift": k, "chi_squared": round(chi_squared(pt), 1), "candidate": pt[:80]})
    return sorted(rows, key=lambda r: r["chi_squared"])


def index_of_coincidence(s: str) -> float:
    n = len(s)
    if n < 2:
        return 0.0
    return sum(v * (v - 1) for v in Counter(s).values()) / (n * (n - 1))


def vigenere_key_lengths(ciphertext: str, max_len: int = 12) -> list[dict]:
    s = letters_only(ciphertext)
    if len(s) < 20:
        raise InvalidInputError("Need at least 20 letters of ciphertext for a meaningful attack.")
    rows = []
    for L in range(1, min(max_len, len(s) // 2) + 1):
        cols = [s[i::L] for i in range(L)]
        ioc = sum(index_of_coincidence(c) for c in cols) / L
        rows.append({"key_length": L, "avg_ioc": round(ioc, 4)})
    return rows


def vigenere_crack(ciphertext: str, max_len: int = 12) -> dict:
    s = letters_only(ciphertext)
    rows = vigenere_key_lengths(ciphertext, max_len)
    # Multiples of the true length also look English-like, so choose the SMALLEST
    # length whose average IoC is close to English (>= 0.06; random text ~0.038).
    english_like = [r for r in rows if r["avg_ioc"] >= 0.06]
    L = english_like[0]["key_length"] if english_like else max(rows, key=lambda r: r["avg_ioc"])["key_length"]
    key = _reduce_period(_solve_columns(s, L))  # safety net: "KEYKEY" -> "KEY"
    plaintext = vigenere(ciphertext, key, decrypt=True).output
    return {"key_length": len(key), "key": key, "plaintext": plaintext, "ioc_table": rows}


def _solve_columns(s: str, L: int) -> str:
    """Every L-th letter was shifted by the same key letter -> solve as Caesar."""
    key = ""
    for i in range(L):
        col = s[i::L]
        best = min(range(26), key=lambda k: chi_squared(caesar(col, k, decrypt=True).output) if k
                   else chi_squared(col))
        key += ALPHA[best]
    return key


def _reduce_period(key: str) -> str:
    for d in range(1, len(key)):
        if len(key) % d == 0 and key[:d] * (len(key) // d) == key:
            return key[:d]
    return key

````

## `core/errors.py`

````python
"""Shared, user-safe exception types.

Every module raises one of these instead of leaking library internals to the
GUI. The message is always safe to show to an end user.
"""


class ShieldError(Exception):
    """Base class for all CryptoShield errors."""


class InvalidKeyError(ShieldError):
    """The key/password/shift supplied is malformed or unusable."""


class InvalidInputError(ShieldError):
    """The plaintext/ciphertext/file supplied is malformed."""


class IntegrityError(ShieldError):
    """Authentication failed: wrong key OR the data was modified."""

````

## `core/hashing.py`

````python
"""Hashing, HMAC and verification using Python's standard ``hashlib``/``hmac``."""
from __future__ import annotations

import hashlib
import hmac
from typing import BinaryIO

from .errors import InvalidInputError, InvalidKeyError

# name -> (constructor, security note)
ALGORITHMS: dict[str, tuple] = {
    "SHA-256": (hashlib.sha256, "Secure. SHA-2 family, 256-bit output. Industry default."),
    "SHA-512": (hashlib.sha512, "Secure. 512-bit output, often faster than SHA-256 on 64-bit CPUs."),
    "SHA3-256": (hashlib.sha3_256, "Secure. Keccak sponge design, unrelated to SHA-2 internals."),
    "BLAKE2b": (hashlib.blake2b, "Secure and very fast. 512-bit output."),
    "SHA-1": (hashlib.sha1, "BROKEN for collisions (SHAttered, 2017). Do not use for security."),
    "MD5": (hashlib.md5, "BROKEN. Collisions in seconds. Shown only for comparison."),
}
INSECURE = {"MD5", "SHA-1"}


def _ctor(name: str):
    if name not in ALGORITHMS:
        raise InvalidInputError(f"Unknown algorithm '{name}'.")
    return ALGORITHMS[name][0]


def hash_text(text: str, algorithm: str = "SHA-256") -> str:
    if text is None:
        raise InvalidInputError("No text supplied.")
    return _ctor(algorithm)(text.encode("utf-8")).hexdigest()


def hash_bytes(data: bytes, algorithm: str = "SHA-256") -> str:
    return _ctor(algorithm)(data).hexdigest()


def hash_stream(fp: BinaryIO, algorithm: str = "SHA-256", chunk: int = 1 << 20) -> str:
    """Hash a file in 1 MB chunks so large files do not fill memory."""
    h = _ctor(algorithm)()
    for block in iter(lambda: fp.read(chunk), b""):
        h.update(block)
    return h.hexdigest()


def hmac_text(text: str, key: str) -> str:
    if not key:
        raise InvalidKeyError("HMAC key must not be empty.")
    return hmac.new(key.encode("utf-8"), (text or "").encode("utf-8"), hashlib.sha256).hexdigest()


def normalize_digest(d: str) -> str:
    return "".join((d or "").split()).lower()


def verify_digest(computed: str, expected: str) -> bool:
    """Constant-time comparison so timing does not leak how many chars matched."""
    exp = normalize_digest(expected)
    if not exp:
        raise InvalidInputError("Expected hash is empty.")
    if any(c not in "0123456789abcdef" for c in exp):
        raise InvalidInputError("Expected hash must be hexadecimal (0-9, a-f).")
    return hmac.compare_digest(normalize_digest(computed), exp)


def bit_difference(hex_a: str, hex_b: str) -> tuple[int, int]:
    """Return (differing bits, total bits) - used for the avalanche demo."""
    a, b = bytes.fromhex(hex_a), bytes.fromhex(hex_b)
    diff = sum(bin(x ^ y).count("1") for x, y in zip(a, b))
    return diff, len(a) * 8

````

## `core/rsa_module.py`

````python
"""RSA public-key cryptography: key generation, OAEP encryption, PSS signatures.

* Encryption uses RSA-OAEP with SHA-256 (never "textbook" RSA or PKCS#1 v1.5).
* Signatures use RSA-PSS with SHA-256 and maximum salt length.
* Hybrid mode wraps a random AES-256-GCM key with RSA-OAEP so messages of any
  length can be encrypted - this is how real systems (TLS, PGP) use RSA.

OAEP maximum plaintext = k - 2*hLen - 2 bytes, where k = key size in bytes and
hLen = 32 for SHA-256. For 2048-bit keys that is 256 - 64 - 2 = 190 bytes.
"""
from __future__ import annotations

import base64
import binascii
import json
import os
from dataclasses import dataclass

from cryptography.exceptions import InvalidSignature, InvalidTag
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from .errors import IntegrityError, InvalidInputError, InvalidKeyError

ALLOWED_SIZES = (2048, 3072, 4096)
_OAEP = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
_PSS = padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH)


@dataclass
class KeyPairPEM:
    private_pem: str
    public_pem: str
    bits: int


def oaep_max_bytes(bits: int) -> int:
    return bits // 8 - 2 * 32 - 2


def generate_keypair(bits: int = 2048, passphrase: str | None = None) -> KeyPairPEM:
    if bits not in ALLOWED_SIZES:
        raise InvalidKeyError(f"Key size must be one of {ALLOWED_SIZES}.")
    key = rsa.generate_private_key(public_exponent=65537, key_size=bits)
    enc = (serialization.BestAvailableEncryption(passphrase.encode())
           if passphrase else serialization.NoEncryption())
    priv = key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, enc)
    pub = key.public_key().public_bytes(serialization.Encoding.PEM,
                                        serialization.PublicFormat.SubjectPublicKeyInfo)
    return KeyPairPEM(priv.decode(), pub.decode(), bits)


def load_public(pem: str) -> rsa.RSAPublicKey:
    if not pem or "BEGIN PUBLIC KEY" not in pem:
        raise InvalidKeyError("Paste a PEM public key (-----BEGIN PUBLIC KEY-----).")
    try:
        key = serialization.load_pem_public_key(pem.strip().encode())
    except (ValueError, TypeError):
        raise InvalidKeyError("Public key PEM is malformed.") from None
    if not isinstance(key, rsa.RSAPublicKey):
        raise InvalidKeyError("This is not an RSA public key.")
    return key


def load_private(pem: str, passphrase: str | None = None) -> rsa.RSAPrivateKey:
    if not pem or "PRIVATE KEY" not in pem:
        raise InvalidKeyError("Paste a PEM private key (-----BEGIN ... PRIVATE KEY-----).")
    try:
        key = serialization.load_pem_private_key(
            pem.strip().encode(), password=passphrase.encode() if passphrase else None)
    except TypeError:
        raise InvalidKeyError("This private key is passphrase-protected: enter the passphrase "
                              "(or a passphrase was given for an unprotected key).") from None
    except ValueError:
        raise InvalidKeyError("Private key is malformed or the passphrase is wrong.") from None
    if not isinstance(key, rsa.RSAPrivateKey):
        raise InvalidKeyError("This is not an RSA private key.")
    return key


def key_details(public_pem: str) -> dict:
    nums = load_public(public_pem).public_numbers()
    n_hex = format(nums.n, "x")
    return {"bits": nums.n.bit_length(), "e": nums.e,
            "n (modulus, hex preview)": n_hex[:32] + "..." + n_hex[-16:],
            "OAEP max plaintext (bytes)": oaep_max_bytes(nums.n.bit_length())}


def _b64d(s: str, what: str) -> bytes:
    try:
        return base64.b64decode("".join((s or "").split()), validate=True)
    except (binascii.Error, ValueError):
        raise InvalidInputError(f"{what} is not valid Base64.") from None


# ---- OAEP ----------------------------------------------------------------
def encrypt(message: str, public_pem: str) -> str:
    if not message:
        raise InvalidInputError("Message is empty.")
    key = load_public(public_pem)
    data = message.encode("utf-8")
    limit = oaep_max_bytes(key.key_size)
    if len(data) > limit:
        raise InvalidInputError(f"Message is {len(data)} bytes but RSA-OAEP with a {key.key_size}-bit key "
                                f"can only encrypt {limit} bytes. Use Hybrid mode for long messages.")
    return base64.b64encode(key.encrypt(data, _OAEP)).decode()


def decrypt(ciphertext_b64: str, private_pem: str, passphrase: str | None = None) -> str:
    key = load_private(private_pem, passphrase)
    ct = _b64d(ciphertext_b64, "Ciphertext")
    if len(ct) != key.key_size // 8:
        raise InvalidInputError("Ciphertext length does not match this key size (wrong key or corrupted data).")
    try:
        return key.decrypt(ct, _OAEP).decode("utf-8")
    except ValueError:
        raise IntegrityError("Decryption failed: wrong private key or the ciphertext was modified.") from None


# ---- Hybrid RSA + AES-GCM -----------------------------------------------
def hybrid_encrypt(message: str, public_pem: str) -> str:
    if not message:
        raise InvalidInputError("Message is empty.")
    key = load_public(public_pem)
    session = AESGCM.generate_key(bit_length=256)
    nonce = os.urandom(12)
    body = AESGCM(session).encrypt(nonce, message.encode("utf-8"), None)
    pkg = {"v": 1, "alg": "RSA-OAEP-SHA256+AES-256-GCM",
           "ek": base64.b64encode(key.encrypt(session, _OAEP)).decode(),
           "n": base64.b64encode(nonce).decode(),
           "ct": base64.b64encode(body).decode()}
    return base64.b64encode(json.dumps(pkg).encode()).decode()


def hybrid_decrypt(package_b64: str, private_pem: str, passphrase: str | None = None) -> str:
    key = load_private(private_pem, passphrase)
    try:
        pkg = json.loads(_b64d(package_b64, "Package"))
        ek, nonce, ct = (base64.b64decode(pkg[f]) for f in ("ek", "n", "ct"))
    except (ValueError, KeyError, TypeError, binascii.Error):
        raise InvalidInputError("Hybrid package is malformed.") from None
    try:
        session = key.decrypt(ek, _OAEP)
        return AESGCM(session).decrypt(nonce, ct, None).decode("utf-8")
    except (ValueError, InvalidTag):
        raise IntegrityError("Decryption failed: wrong private key or the package was modified.") from None


# ---- PSS signatures -----------------------------------------------------
def sign(message: str, private_pem: str, passphrase: str | None = None) -> str:
    if message is None or message == "":
        raise InvalidInputError("Message is empty.")
    key = load_private(private_pem, passphrase)
    return base64.b64encode(key.sign(message.encode("utf-8"), _PSS, hashes.SHA256())).decode()


def verify(message: str, signature_b64: str, public_pem: str) -> bool:
    """True if valid; False if the message/signature/key do not match."""
    key = load_public(public_pem)
    sig = _b64d(signature_b64, "Signature")
    try:
        key.verify(sig, (message or "").encode("utf-8"), _PSS, hashes.SHA256())
        return True
    except InvalidSignature:
        return False

````

## `tests/conftest.py`

````python
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core import rsa_module  # noqa: E402  (import after sys.path fix)


@pytest.fixture(scope="session")
def keypair():
    """One 2048-bit key pair shared by all RSA tests (generation takes ~0.1-1 s)."""
    return rsa_module.generate_keypair(2048)


@pytest.fixture(scope="session")
def protected_keypair():
    return rsa_module.generate_keypair(2048, passphrase="s3cret-pass")

````

## `tests/test_aes.py`

````python
import base64

import pytest

from core import aes_module as aes
from core.errors import IntegrityError, InvalidInputError, InvalidKeyError

FAST = 100_000  # minimum allowed iterations: keeps tests quick


def test_text_round_trip():
    token, _ = aes.encrypt_text("Top secret ✓ unicode", "correct horse", FAST)
    assert aes.decrypt_text(token, "correct horse") == "Top secret ✓ unicode"


def test_default_iterations_are_at_least_600k():
    assert aes.DEFAULT_ITERATIONS >= 600_000


def test_same_plaintext_gives_different_ciphertexts():
    a, _ = aes.encrypt_text("same", "pw", FAST)
    b, _ = aes.encrypt_text("same", "pw", FAST)
    assert a != b  # random salt and nonce every time


def test_wrong_password_rejected():
    token, _ = aes.encrypt_text("hello", "right-password", FAST)
    with pytest.raises(IntegrityError):
        aes.decrypt_text(token, "wrong-password")


@pytest.mark.parametrize("offset", [aes.HEADER_LEN, -1, 10])  # ciphertext, tag, salt
def test_tampered_container_rejected(offset):
    blob, _ = aes.encrypt_bytes(b"amount=100", "pw", FAST)
    bad = bytearray(blob)
    bad[offset] ^= 0x01
    with pytest.raises(IntegrityError):
        aes.decrypt_bytes(bytes(bad), "pw")


def test_tampered_iteration_count_rejected():
    blob, _ = aes.encrypt_bytes(b"x", "pw", FAST)
    bad = bytearray(blob)
    bad[7] ^= 0x01  # changes the iteration count inside the authenticated header
    with pytest.raises(IntegrityError):
        aes.decrypt_bytes(bytes(bad), "pw")


def test_file_round_trip_binary():
    data = bytes(range(256)) * 1000
    blob, info = aes.encrypt_bytes(data, "file-pw", FAST)
    assert info.container_len == len(data) + aes.HEADER_LEN + aes.TAG_LEN
    assert aes.decrypt_bytes(blob, "file-pw") == data


def test_empty_password_rejected():
    with pytest.raises(InvalidKeyError):
        aes.encrypt_text("hello", "", FAST)


def test_empty_plaintext_rejected():
    with pytest.raises(InvalidInputError):
        aes.encrypt_text("", "pw", FAST)


def test_invalid_base64_rejected():
    with pytest.raises(InvalidInputError):
        aes.decrypt_text("this is not base64!!", "pw")


def test_bad_file_rejected():
    with pytest.raises(InvalidInputError):
        aes.decrypt_bytes(b"just some random file contents that are long enough", "pw")


def test_truncated_file_rejected():
    blob, _ = aes.encrypt_bytes(b"hello", "pw", FAST)
    with pytest.raises(InvalidInputError):
        aes.decrypt_bytes(blob[:20], "pw")


def test_too_few_iterations_rejected():
    with pytest.raises(InvalidKeyError):
        aes.encrypt_text("hi", "pw", 1000)


def test_key_derivation_is_deterministic_for_same_salt():
    salt = b"\x00" * 16
    assert aes.derive_key("pw", salt, FAST) == aes.derive_key("pw", salt, FAST)
    assert len(aes.derive_key("pw", salt, FAST)) == 32


def test_base64_token_structure():
    token, _ = aes.encrypt_text("hi", "pw", FAST)
    assert base64.b64decode(token)[:4] == aes.MAGIC

````

## `tests/test_ai.py`

````python
import pytest

from ai import dataset, features, phishing, predictor, train_model


@pytest.fixture(scope="module")
def model():
    return predictor.load_model()[0]


def test_dataset_is_balanced_and_labelled():
    X, y = dataset.synthesize(n_per_class=200)
    assert len(X) == 600 and {y.count(i) for i in range(3)} == {200}


def test_dataset_is_reproducible():
    assert dataset.synthesize(50, seed=1) == dataset.synthesize(50, seed=1)


def test_feature_vector_length():
    assert len(features.vector("abc")) == len(features.FEATURE_NAMES) >= 15


def test_feature_detectors():
    f = features.extract("qwerty123")
    assert f["keyboard_run"] >= 6 and f["sequence_run"] >= 3 and f["is_common"] == 1.0
    assert features.extract("P@ssw0rd")["is_common"] == 1.0  # leetspeak undone


def test_saved_model_accuracy_above_threshold():
    _, report = predictor.load_model()
    assert report.accuracy >= 0.95
    assert report.accuracy > report.baseline_accuracy


def test_small_training_run_works():
    _, rep = train_model.train(n_per_class=300, path=None)  # path=None: do not overwrite model.joblib
    assert rep.accuracy >= 0.9 and len(rep.confusion) == 3


@pytest.mark.parametrize("pw", ["123456", "password", "qwerty", "ahmed1999", "iloveyou", "P@ssw0rd"])
def test_obvious_weak_passwords(model, pw):
    assert predictor.analyze(pw, model).label == "Weak"


@pytest.mark.parametrize("pw", ["xK9#mQ2$vL7!pR4z", "Velvet-Harbor-Quartz-Ember-42", "k8f3n2p9q1w7z5x0m4"])
def test_obvious_strong_passwords(model, pw):
    assert predictor.analyze(pw, model).label == "Strong"


def test_confidence_and_probabilities(model):
    v = predictor.analyze("Summer2024!", model)
    assert abs(sum(v.probabilities.values()) - 1) < 1e-6 and 0 < v.confidence <= 1


def test_weak_password_gets_tips_and_instant_crack(model):
    v = predictor.analyze("password1", model)
    assert v.crack_time == "instantly" and len(v.tips) >= 2


def test_empty_password_rejected(model):
    with pytest.raises(ValueError):
        predictor.analyze("", model)


def test_generated_passwords_are_strong(model):
    for _ in range(5):
        assert predictor.analyze(predictor.generate_password(16), model).label == "Strong"


def test_phishing_detector_basic_cases():
    pipe, _ = phishing.load_or_train()
    assert phishing.classify("Hi Sara, see you at the lecture on Monday.", pipe).final == "Legitimate"
    v = phishing.classify("Your account is suspended. Verify your password at http://10.0.0.5/login", pipe)
    assert v.final != "Legitimate" and "Link points to a raw IP address" in v.flags


def test_phishing_detector_realistic_accuracy():
    pipe, _ = phishing.load_or_train()
    assert phishing.evaluate_realistic(pipe)["accuracy"] >= 0.85

````

## `tests/test_classical.py`

````python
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

````

## `tests/test_cryptanalysis.py`

````python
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

````

## `tests/test_hashing.py`

````python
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

````

## `tests/test_rsa.py`

````python
import base64

import pytest

from core import rsa_module as rsa
from core.errors import IntegrityError, InvalidInputError, InvalidKeyError


def test_keypair_is_2048_bits(keypair):
    d = rsa.key_details(keypair.public_pem)
    assert d["bits"] == 2048 and d["e"] == 65537


def test_oaep_round_trip(keypair):
    ct = rsa.encrypt("Meet at gate 3", keypair.public_pem)
    assert rsa.decrypt(ct, keypair.private_pem) == "Meet at gate 3"


def test_oaep_is_randomized(keypair):
    assert rsa.encrypt("same", keypair.public_pem) != rsa.encrypt("same", keypair.public_pem)


def test_oaep_message_too_long(keypair):
    with pytest.raises(InvalidInputError):
        rsa.encrypt("x" * 191, keypair.public_pem)  # limit is 190 bytes


def test_oaep_max_length_allowed(keypair):
    msg = "y" * rsa.oaep_max_bytes(2048)
    assert rsa.decrypt(rsa.encrypt(msg, keypair.public_pem), keypair.private_pem) == msg


def test_decrypt_with_wrong_private_key(keypair):
    other = rsa.generate_keypair(2048)
    ct = rsa.encrypt("secret", keypair.public_pem)
    with pytest.raises(IntegrityError):
        rsa.decrypt(ct, other.private_pem)


def test_tampered_rsa_ciphertext(keypair):
    raw = bytearray(base64.b64decode(rsa.encrypt("secret", keypair.public_pem)))
    raw[5] ^= 0xFF
    with pytest.raises(IntegrityError):
        rsa.decrypt(base64.b64encode(raw).decode(), keypair.private_pem)


def test_hybrid_round_trip_long_message(keypair):
    msg = "Long report. " * 500
    pkg = rsa.hybrid_encrypt(msg, keypair.public_pem)
    assert rsa.hybrid_decrypt(pkg, keypair.private_pem) == msg


def test_sign_verify_valid(keypair):
    sig = rsa.sign("approve invoice 1042", keypair.private_pem)
    assert rsa.verify("approve invoice 1042", sig, keypair.public_pem) is True


def test_verify_fails_on_modified_message(keypair):
    sig = rsa.sign("Pay 100 EGP", keypair.private_pem)
    assert rsa.verify("Pay 900 EGP", sig, keypair.public_pem) is False


def test_verify_fails_with_other_public_key(keypair):
    other = rsa.generate_keypair(2048)
    sig = rsa.sign("hello", keypair.private_pem)
    assert rsa.verify("hello", sig, other.public_pem) is False


def test_invalid_public_key_rejected():
    with pytest.raises(InvalidKeyError):
        rsa.encrypt("hi", "-----BEGIN PUBLIC KEY-----\nnot a key\n-----END PUBLIC KEY-----")


def test_missing_key_rejected():
    with pytest.raises(InvalidKeyError):
        rsa.encrypt("hi", "")


def test_passphrase_protected_key(protected_keypair):
    ct = rsa.encrypt("hi", protected_keypair.public_pem)
    assert rsa.decrypt(ct, protected_keypair.private_pem, "s3cret-pass") == "hi"
    with pytest.raises(InvalidKeyError):
        rsa.decrypt(ct, protected_keypair.private_pem, "wrong-pass")
    with pytest.raises(InvalidKeyError):
        rsa.decrypt(ct, protected_keypair.private_pem)  # passphrase missing


def test_invalid_key_size_rejected():
    with pytest.raises(InvalidKeyError):
        rsa.generate_keypair(1024)


def test_invalid_signature_base64(keypair):
    with pytest.raises(InvalidInputError):
        rsa.verify("hi", "%%%not-base64%%%", keypair.public_pem)

````

## `ui/__init__.py`

````python

````

## `ui/guilloche.py`

````python
"""Guilloché patterns drawn with math, like the engraved line-work on banknotes and passports.

Security printers use these interlaced curves because they are hard to forge. CryptoShield uses
them as its visual signature. Everything is generated here as plain SVG; no image files.
"""
from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

BRASS = "#C9A35B"
BRASS_SOFT = "#8E7443"
INK_LINE = "#3A5072"


STATIC = Path(__file__).resolve().parents[1] / "static"
URL = "app/static/"  # Streamlit static serving (server.enableStaticServing = true)


def _path(points: list[tuple[float, float]]) -> str:
    head, *rest = points
    return f"M{head[0]:.1f},{head[1]:.1f}" + "".join(f"L{x:.1f},{y:.1f}" for x, y in rest) + "Z"


def _ring(cx: float, cy: float, steps: int, radius) -> str:
    pts = []
    for i in range(steps):
        th = 2 * math.pi * i / steps
        r = radius(th)
        pts.append((cx + r * math.cos(th), cy + r * math.sin(th)))
    return _path(pts)


def rosette_svg(size: int = 360) -> str:
    """Banknote-style rosette with a padlock seal in the centre. Used once, on the dashboard.

    Each layer is a family of closed polar curves r(θ) whose phase shifts a little per copy;
    overlapping copies weave into the rope pattern seen on security print.
    """
    c = size / 2
    k = size / 360
    layers = []
    n = 18  # outer rope: 18 lobes, 16 interlaced strands
    for i in range(16):
        ph = 2 * math.pi * i / 16
        layers.append((_ring(c, c, 1080, lambda t, ph=ph: k * (150 + 16 * math.sin(n * t + ph))),
                       INK_LINE, 0.6, 0.95))
    for i in range(10):  # brass lattice ring
        ph = 2 * math.pi * i / 10
        layers.append((_ring(c, c, 1080, lambda t, ph=ph: k * (104 + 20 * math.sin(12 * t + ph)
                                                                + 6 * math.sin(36 * t - ph))),
                       BRASS, 0.7, 0.8))
    for i in range(8):  # inner petals
        ph = 2 * math.pi * i / 8 / 8
        layers.append((_ring(c, c, 720, lambda t, ph=ph: k * (40 + 26 * abs(math.sin(4 * t + ph)))),
                       BRASS_SOFT, 0.6, 0.9))
    paths = "".join(
        f'<path class="cs-ros-line" d="{d}" fill="none" stroke="{col}" '
        f'stroke-width="{w}" stroke-opacity="{o}"/>'
        for d, col, w, o in layers
    )
    lock = (
        f'<g transform="translate({c - 22 * k:.1f},{c - 26 * k:.1f}) scale({k:.3f})">'
        f'<circle cx="22" cy="26" r="31" fill="#0F1B2D" stroke="{BRASS}" stroke-width="1.5"/>'
        f'<path d="M12 24 V17 a10 10 0 0 1 20 0 V24" fill="none" stroke="{BRASS}" stroke-width="3"/>'
        f'<rect x="8" y="24" width="28" height="21" rx="3" fill="{BRASS}"/>'
        f'<circle cx="22" cy="33" r="3" fill="#0F1B2D"/><rect x="20.8" y="34" width="2.4" height="6" fill="#0F1B2D"/>'
        f"</g>"
    )
    return f'<svg viewBox="0 0 {size} {size}" xmlns="http://www.w3.org/2000/svg">{paths}{lock}</svg>'


def band_svg(width: int = 1200, height: int = 40, lines: int = 12) -> str:
    """Horizontal guilloché rope: phase-shifted waves that weave together. Each page's top rule."""
    paths = []
    mid = height / 2
    for i in range(lines):
        ph = 2 * math.pi * i / lines
        pts = []
        for x in range(0, width + 1, 3):
            t = x / width * 2 * math.pi
            y = mid + height * 0.4 * math.sin(24 * t + ph) * (0.75 + 0.25 * math.cos(3 * t))
            pts.append(f"{x},{y:.1f}")
        col, op = (BRASS, 0.75) if i % 4 == 0 else (INK_LINE, 0.9)
        paths.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" '
                     f'stroke-width="0.6" stroke-opacity="{op}" vector-effect="non-scaling-stroke"/>')
    return (f'<svg viewBox="0 0 {width} {height}" preserveAspectRatio="none" '
            f'xmlns="http://www.w3.org/2000/svg">{"".join(paths)}</svg>')


@lru_cache(maxsize=1)
def ensure_assets() -> None:
    """Write the SVGs into static/ once. st.html strips inline <svg>, and a cached file is lighter anyway."""
    STATIC.mkdir(exist_ok=True)
    for name, make in (("rosette.svg", rosette_svg), ("band.svg", band_svg)):
        f = STATIC / name
        if not f.exists():
            f.write_text(make(), encoding="utf-8")


def rosette() -> str:
    ensure_assets()
    return f'<img class="cs-rosette" src="{URL}rosette.svg" alt="Guilloché seal with a padlock">'


def band() -> str:
    ensure_assets()
    return f'<img class="cs-band" src="{URL}band.svg" alt="">'


if __name__ == "__main__":  # python -m ui.guilloche  -> regenerate the files
    for n in ("rosette.svg", "band.svg"):
        (STATIC / n).unlink(missing_ok=True)
    ensure_assets.cache_clear()
    ensure_assets()
    print("Wrote", STATIC / "rosette.svg", "and", STATIC / "band.svg")

````

## `ui/models.py`

````python
"""Load each ML model once per server process (Streamlit cache)."""
import streamlit as st

from ai import phishing, predictor


@st.cache_resource(show_spinner="Loading password model...")
def password_model():
    return predictor.load_model()


@st.cache_resource(show_spinner="Loading phishing model...")
def phishing_model():
    return phishing.load_or_train()

````

## `ui/theme.py`

````python
"""Shared look-and-feel for every page: the "Intaglio" design system.

Palette (see also .streamlit/config.toml):
    ink      #0F1B2D  page background, like dark security paper
    surface  #16243A  raised panels
    rule     #2A3B57  borders and hairlines
    paper    #EDE6D6  body text
    brass    #C9A35B  accent: actions, focus, the engraved line-work
    status   verified #5FB3A1 · caution #E8A33D · rejected #D9695F · note #8FB2E0
"""
from __future__ import annotations

import html
import re
from contextlib import contextmanager
from pathlib import Path

import streamlit as st

from core.errors import IntegrityError, InvalidInputError, InvalidKeyError, ShieldError
from ui import guilloche

ASSETS = Path(__file__).resolve().parents[1] / "assets"

INK, SURFACE, RULE, PAPER, MUTED = "#0F1B2D", "#16243A", "#2A3B57", "#EDE6D6", "#9AA3B2"
BRASS, BRASS_LIGHT = "#C9A35B", "#E2C489"
OK, WARN, BAD, INFO = "#5FB3A1", "#E8A33D", "#D9695F", "#8FB2E0"
SERIES = [BRASS, INFO, OK, WARN, "#B29BD8", BAD]  # chart order

CSS = """
<style>
:root{
  --ink:#0F1B2D; --ink-deep:#0B1524; --surface:#16243A; --surface-2:#1B2B45;
  --rule:#2A3B57; --rule-soft:#1E2D45; --paper:#EDE6D6; --muted:#9AA3B2; --faint:#6F7C90;
  --brass:#C9A35B; --brass-light:#E2C489; --brass-ink:#1A1408;
  --ok:#5FB3A1; --warn:#E8A33D; --bad:#D9695F; --info:#8FB2E0;
  --mono:"JetBrains Mono", Consolas, monospace;
}

/* ---------- canvas ---------- */
.stApp{background:
   radial-gradient(1200px 500px at 85% -10%, rgba(201,163,91,.07), transparent 60%),
   var(--ink);}
.block-container{padding-top:1.6rem !important; padding-bottom:4rem !important; max-width:1180px;}
header[data-testid="stHeader"]{background:transparent;}
::selection{background:rgba(201,163,91,.35); color:var(--paper);}

/* ---------- type ---------- */
h1{letter-spacing:-.035em !important; line-height:1.02 !important;}
h2,h3{letter-spacing:-.02em !important;}
.stMarkdown p, .stMarkdown li{line-height:1.6;}
.stMarkdown p, .stMarkdown li, .stCaption{max-width:78ch;}
.stMarkdown code{font-size:.86em; padding:.1em .35em; border-radius:4px;
  background:var(--ink-deep); color:var(--brass-light); border:1px solid var(--rule-soft);}
[data-testid="stCaptionContainer"]{color:var(--muted) !important;}
hr{border-color:var(--rule-soft) !important;}

/* ---------- page header ---------- */
.cs-head{position:relative; margin:0 0 .2rem;}
.cs-sub code{font-family:var(--mono); font-size:.86em; color:var(--brass-light);}
.cs-band{display:block; width:100%; height:28px; margin-bottom:1.1rem;
  -webkit-mask-image:linear-gradient(90deg,#000 0%,#000 55%,transparent 100%);
          mask-image:linear-gradient(90deg,#000 0%,#000 55%,transparent 100%);}
.cs-crumb{font-size:.85rem; color:var(--brass); font-weight:550; margin:0 0 .35rem;}
.cs-crumb span{color:var(--faint); margin:0 .45rem;}
.cs-title{font-size:2.6rem; font-weight:720; letter-spacing:-.035em; line-height:1.05;
  color:var(--paper); margin:0;}
.cs-sub{color:var(--muted); font-size:1.05rem; line-height:1.55; max-width:68ch; margin:.6rem 0 0;}

/* ---------- section heading inside a page ---------- */
.cs-section{display:flex; align-items:baseline; gap:.8rem; margin:1.6rem 0 .1rem;
  padding-bottom:.55rem; border-bottom:1px solid var(--rule-soft);}
.cs-section h3{margin:0 !important; padding:0 !important; font-size:1.25rem !important;}
.cs-section .cs-step{font-family:var(--mono); font-size:.8rem; color:var(--brass);
  border:1px solid rgba(201,163,91,.45); border-radius:4px; padding:.05rem .4rem;}
.cs-section .cs-note{color:var(--faint); font-size:.88rem; margin-left:auto;}

/* ---------- seals (badges) ---------- */
.cs-seals{display:flex; flex-wrap:wrap; gap:.45rem; margin:.3rem 0 .8rem;}
.cs-seal{display:inline-flex; align-items:center; gap:.45rem; padding:.28rem .7rem .28rem .6rem;
  border-radius:999px; font-size:.82rem; font-weight:550; line-height:1.2;
  border:1px solid; background:rgba(255,255,255,.015);}
.cs-seal::before{content:""; width:.45rem; height:.45rem; border-radius:50%; background:currentColor;
  box-shadow:0 0 0 3px color-mix(in srgb, currentColor 18%, transparent);}
.cs-ok  {color:var(--ok);   border-color:color-mix(in srgb,var(--ok) 40%,transparent);}
.cs-warn{color:var(--warn); border-color:color-mix(in srgb,var(--warn) 40%,transparent);}
.cs-bad {color:var(--bad);  border-color:color-mix(in srgb,var(--bad) 45%,transparent);}
.cs-info{color:var(--info); border-color:color-mix(in srgb,var(--info) 40%,transparent);}

/* ---------- verdict stamp ---------- */
.cs-verdict{display:inline-block; font-size:1.9rem; font-weight:750; letter-spacing:-.02em;
  padding:.2rem .9rem .25rem; margin:.2rem 0 .5rem; border:2px solid currentColor; border-radius:6px;
  transform:rotate(-2deg); box-shadow:inset 0 0 0 3px var(--ink), inset 0 0 0 4px currentColor;}
@media (prefers-reduced-motion:no-preference){
  .cs-verdict{animation:cs-stamp .28s cubic-bezier(.2,1.4,.4,1) both;}
  @keyframes cs-stamp{from{transform:rotate(-2deg) scale(1.35); opacity:0} to{transform:rotate(-2deg) scale(1); opacity:1}}
}

/* ---------- sidebar ---------- */
section[data-testid="stSidebar"]{border-right:1px solid var(--rule-soft);}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]{border-radius:5px; margin:1px 0;
  border-left:2px solid transparent; padding-left:.6rem;}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover{background:rgba(201,163,91,.07);}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"]{
  background:linear-gradient(90deg, rgba(201,163,91,.16), rgba(201,163,91,.03));
  border-left-color:var(--brass);}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] span{color:var(--paper) !important;}
section[data-testid="stSidebar"] [data-testid="stNavSectionHeader"]{color:var(--faint) !important;
  font-size:.78rem !important; font-weight:600 !important; margin-top:.6rem;}
.cs-side-note{font-size:.8rem; color:var(--faint); line-height:1.5;}
.cs-side-note b{color:var(--muted); font-weight:600;}

/* ---------- buttons ---------- */
.stButton button, .stDownloadButton button, .stFormSubmitButton button{
  font-weight:600; letter-spacing:.005em; transition:background .15s, border-color .15s, transform .05s;}
.stButton button:active, .stDownloadButton button:active{transform:translateY(1px);}
.stButton button[kind="primary"], .stDownloadButton button[kind="primary"]{
  background:var(--brass); border-color:var(--brass); color:var(--brass-ink);
  box-shadow:0 1px 0 rgba(255,255,255,.25) inset, 0 6px 18px -8px rgba(201,163,91,.6);}
.stButton button[kind="primary"]:hover{background:var(--brass-light); border-color:var(--brass-light); color:var(--brass-ink);}
.stButton button[kind="primary"] *{color:var(--brass-ink) !important;}
.stButton button[kind="secondary"], .stDownloadButton button[kind="secondary"]{
  background:transparent; border-color:var(--rule);}
.stButton button[kind="secondary"]:hover, .stDownloadButton button[kind="secondary"]:hover{
  border-color:var(--brass); color:var(--brass-light);}
button:focus-visible, a:focus-visible, [role="tab"]:focus-visible{
  outline:2px solid var(--brass-light) !important; outline-offset:2px;}

/* ---------- inputs ---------- */
[data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="select"] > div{
  background:var(--ink-deep) !important; border-color:var(--rule) !important;}
[data-baseweb="input"]:focus-within, [data-baseweb="textarea"]:focus-within{
  border-color:var(--brass) !important; box-shadow:0 0 0 3px rgba(201,163,91,.15);}
textarea, input{caret-color:var(--brass-light);}
/* ciphertext inputs only (by widget key); ordinary messages stay in the text face */
.st-key-bf_ct textarea, .st-key-fa_t textarea, .st-key-v_ct textarea{font-family:var(--mono); font-size:.88rem; line-height:1.6;}
[data-testid="stWidgetLabel"] p{font-weight:550; color:#D5CDBB;}
[data-testid="stFileUploaderDropzone"]{background:var(--ink-deep); border:1px dashed var(--rule);}

/* ---------- tabs: engraved underline ---------- */
.stTabs [data-baseweb="tab-list"]{gap:1.6rem; border-bottom:1px solid var(--rule-soft);}
.stTabs [data-baseweb="tab"]{padding:.55rem 0; font-weight:600; color:var(--muted);}
.stTabs [data-baseweb="tab"][aria-selected="true"]{color:var(--paper);}
.stTabs [data-baseweb="tab-highlight"]{background:var(--brass); height:2px;}
.stTabs [data-baseweb="tab-border"]{display:none;}

/* ---------- code / ciphertext ---------- */
div[data-testid="stCode"] pre{white-space:pre-wrap !important; word-break:break-all;
  border:1px solid var(--rule-soft); border-left:2px solid var(--brass); background:var(--ink-deep) !important;}
div[data-testid="stCode"] code{font-size:.84rem !important; line-height:1.6 !important;}

/* ---------- metrics as a ledger strip ---------- */
[data-testid="stMetric"]{padding:.2rem 0 .2rem 1rem; border-left:1px solid var(--rule);}
[data-testid="stMetricLabel"] p{color:var(--muted) !important; font-size:.85rem !important;}
[data-testid="stMetricValue"]{letter-spacing:-.03em;}

/* ---------- panels ---------- */
[data-testid="stExpander"] details{border:1px solid var(--rule-soft) !important; border-radius:6px;
  background:linear-gradient(180deg, rgba(27,43,69,.55), rgba(22,36,58,.25));}
[data-testid="stExpander"] summary{font-weight:600;}
[data-testid="stExpander"] summary:hover{color:var(--brass-light);}
[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"]){border-color:var(--rule-soft);}
[data-testid="stAlert"]{border-radius:6px;}
[data-testid="stAlertContainer"]{border:1px solid rgba(255,255,255,.05);}
.stProgress > div > div > div > div{background:var(--brass);}
[data-testid="stDataFrame"]{border:1px solid var(--rule-soft); border-radius:6px;}

/* ---------- dashboard hero ---------- */
.cs-hero{display:grid; grid-template-columns:minmax(0,1.25fr) minmax(0,.9fr); gap:2.5rem;
  align-items:center; margin:.4rem 0 .6rem;}
.cs-hero h1.cs-wordmark{font-size:clamp(3rem, 7vw, 5.4rem); font-weight:780; letter-spacing:-.055em;
  line-height:.92; margin:0; padding:0; color:var(--paper);}
.cs-cipherline{font-family:var(--mono); font-size:.95rem; color:var(--faint); margin:.9rem 0 1.3rem;
  display:flex; gap:.7rem; align-items:center; flex-wrap:wrap;}
.cs-cipherline .k{color:var(--brass); border:1px solid rgba(201,163,91,.4); border-radius:4px; padding:0 .4rem;}
.cs-cipherline .ct{color:var(--brass-light); letter-spacing:.12em;}
.cs-hero p.lede{font-size:1.15rem; line-height:1.6; color:#CFC7B5; max-width:52ch; margin:0 0 1.1rem;}
.cs-hero .cs-seals{max-width:560px;}
.cs-rosette{width:100%; max-width:380px; display:block; margin-left:auto;}
@media (prefers-reduced-motion:no-preference){
  .cs-rosette{animation:cs-turn 140s linear infinite;}
  @keyframes cs-turn{to{transform:rotate(360deg)}}
}
@media (max-width:820px){ .cs-hero{grid-template-columns:1fr;} .cs-rosette{max-width:240px; margin:0 auto;} }

/* ---------- ledger (dashboard stats) ---------- */
.cs-ledger{display:grid; grid-template-columns:repeat(4,1fr); border-top:1px solid var(--rule);
  border-bottom:1px solid var(--rule); margin:0 0 .6rem;}
.cs-ledger div{padding:1rem 1.1rem; border-left:1px solid var(--rule-soft);}
.cs-ledger div:first-child{border-left:0; padding-left:0;}
.cs-ledger b{display:block; font-size:2.1rem; font-weight:700; letter-spacing:-.04em; line-height:1.1;
  margin-bottom:.25rem; color:var(--paper);}
.cs-ledger span{font-size:.86rem; color:var(--muted);}
@media (max-width:820px){
  .block-container{padding-top:3.6rem !important;}
  .cs-ledger{grid-template-columns:repeat(2,1fr);}
  .cs-ledger div:nth-child(odd){border-left:0; padding-left:0;}
  .cs-mod{grid-template-columns:2.4rem 1fr;} .cs-mod-desc{grid-column:2;}
}

/* ---------- module index ---------- */
.cs-index-group{color:var(--faint); font-size:.85rem; font-weight:600; margin:1.3rem 0 .1rem;}
.cs-index-group:first-child{margin-top:0;}
.cs-mod{display:grid; grid-template-columns:2.4rem minmax(0,15rem) minmax(0,1fr); gap:1rem; align-items:center;
  padding:.85rem .6rem; border-bottom:1px solid var(--rule-soft); text-decoration:none !important;
  color:inherit !important; border-radius:4px; transition:background .15s;}
.cs-mod:hover{background:rgba(201,163,91,.06);}
.cs-mod:hover .cs-mod-name{color:var(--brass-light);}
.cs-mod .ico{font-family:"Material Symbols Rounded"; font-size:1.35rem; color:var(--brass);
  width:2.4rem; height:2.4rem; display:grid; place-items:center; border:1px solid var(--rule); border-radius:50%;}
.cs-mod-name{font-weight:650; font-size:1.02rem; color:var(--paper);}
.cs-mod-desc{color:var(--muted); font-size:.93rem; line-height:1.45;}

/* ---------- demo route (a real sequence, so numbered) ---------- */
.cs-route{list-style:none; padding:0; margin:.4rem 0 0; counter-reset:step; position:relative;}
.cs-route li{position:relative; padding:0 0 1.05rem 2.8rem; counter-increment:step; color:#CFC7B5; line-height:1.55;}
.cs-route li::before{content:counter(step); position:absolute; left:0; top:-.05rem; width:1.75rem; height:1.75rem;
  border-radius:50%; border:1px solid var(--brass); color:var(--brass); font-size:.82rem; font-weight:650;
  display:grid; place-items:center; background:var(--ink);}
.cs-route li::after{content:""; position:absolute; left:.87rem; top:1.75rem; bottom:.1rem; width:1px; background:var(--rule);}
.cs-route li:last-child::after{display:none;}
.cs-route b{color:var(--paper); font-weight:650;}
.cs-route code{font-family:var(--mono); font-size:.85em; color:var(--brass-light);}
</style>
"""

KIND_BY_LABEL = {"Weak": "bad", "Medium": "warn", "Strong": "ok",
                 "Legitimate": "ok", "Spam": "warn", "Phishing": "bad", "Suspicious": "warn"}
COLOR_BY_KIND = {"ok": OK, "warn": WARN, "bad": BAD, "info": INFO}


def inject_css() -> None:
    """Called once per run from app.py, before the page script."""
    st.html(CSS)


def page(section: str, title: str, subtitle: str = "") -> None:
    """Standard page header: guilloché rule, breadcrumb, title, subtitle."""
    sub = re.sub(r"`([^`]+)`", r"<code>\1</code>", subtitle)  # app-controlled text, inline code only
    sub = f'<p class="cs-sub">{sub}</p>' if subtitle else ""
    st.html(
        f'<div class="cs-head">{guilloche.band()}'
        f'<p class="cs-crumb">CryptoShield<span>/</span>{section}</p>'
        f'<h1 class="cs-title">{title}</h1>{sub}</div>'
    )


def section(title: str, step: str | None = None, note: str = "") -> None:
    """Heading for a block inside a page. `step` only when the blocks really are a sequence."""
    s = f'<span class="cs-step">{step}</span>' if step else ""
    n = f'<span class="cs-note">{note}</span>' if note else ""
    st.html(f'<div class="cs-section">{s}<h3>{title}</h3>{n}</div>')


def badge(text: str, kind: str = "info") -> str:
    """Seal HTML. `text` is escaped, so model output and flags are safe to show."""
    return f'<span class="cs-seal cs-{kind}">{html.escape(text)}</span>'


def badges(*items: tuple[str, str]) -> None:
    st.html('<div class="cs-seals">' + "".join(badge(t, k) for t, k in items) + "</div>")


def verdict(label: str, caption: str = "") -> None:
    """A rubber-stamp result: Weak / Strong / Phishing ..."""
    color = COLOR_BY_KIND.get(KIND_BY_LABEL.get(label, "warn"), WARN)
    st.html(f'<div class="cs-verdict" style="color:{color}">{html.escape(label)}</div>')
    if caption:
        st.caption(caption)


@contextmanager
def guarded(action: str = "Operation"):
    """Turn validation/crypto errors into friendly messages. Never show tracebacks."""
    try:
        yield
    except IntegrityError as e:
        st.error(f"**Integrity check failed.** {e}", icon=":material/gpp_bad:")
    except InvalidKeyError as e:
        st.error(f"**Invalid key.** {e}", icon=":material/key_off:")
    except (InvalidInputError, ValueError) as e:
        st.error(f"**Invalid input.** {e}", icon=":material/error:")
    except ShieldError as e:
        st.error(f"**{action} failed.** {e}", icon=":material/error:")
    except Exception:  # unexpected: hide internals from the user
        st.error(f"**{action} failed** because of an unexpected error. Check your inputs and try again.",
                 icon=":material/error:")


def how_it_works(body_md: str, expanded: bool = False) -> None:
    with st.expander("How it works", expanded=expanded, icon=":material/menu_book:"):
        st.markdown(body_md)


# ---------------------------------------------------------------- charts
def style_axes(fig, ax, title: str | None = None) -> None:
    """Make a matplotlib figure match the app: ink background, hairline grid, paper text."""
    fig.patch.set_facecolor(INK)
    ax.set_facecolor(INK)
    ax.tick_params(colors=MUTED, labelsize=9, length=0)
    for side, s in ax.spines.items():
        s.set_visible(side == "bottom")
        s.set_color(RULE)
    ax.grid(axis="y", color="#1E2D45", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.xaxis.label.set_color(MUTED)
    ax.yaxis.label.set_color(MUTED)
    if title:
        ax.set_title(title, color=PAPER, loc="left", fontsize=11, fontweight="semibold", pad=12)


def style_legend(ax) -> None:
    """Legend sits above the plot area, right-aligned, so it never covers data."""
    leg = ax.legend(frameon=False, labelcolor=PAPER, fontsize=9, loc="lower right",
                    bbox_to_anchor=(1.0, 1.0), ncol=4, handlelength=1.4, columnspacing=1.2)
    if leg:
        leg.set_title(None)

````

## `views/about.py`

````python
import streamlit as st

from ui.theme import page

page("Info", "About & Credits", "What CryptoShield is, how it is built, and who inspired it.")

st.markdown("""
### Project
CryptoShield is a university project for the course *Cryptographic Algorithms and AI-Based Security Applications*.
It combines classical and modern cryptography, cryptanalysis, a working machine-learning security feature and a
tested graphical interface.

### Architecture
| Layer | Folder | Responsibility |
|---|---|---|
| GUI | `app.py`, `views/`, `ui/` | Streamlit pages, theme, friendly error handling |
| Crypto core | `core/` | Algorithms, validation, typed errors; no GUI code |
| AI | `ai/` | Dataset generator, features, training, prediction |
| Tests | `tests/` | pytest suite, also runnable from the Test Results page |

The crypto core never imports Streamlit, so every algorithm can be tested and reused on its own.

### Security considerations
* Classical ciphers are **educational only**; the Cryptanalysis Lab breaks them in milliseconds.
* AES uses **authenticated** encryption (GCM). A wrong password and modified data are both rejected, and nothing is released.
* Passwords become keys only through **PBKDF2-HMAC-SHA256, 600,000 iterations, random salt**.
* RSA uses **OAEP** padding for encryption and **PSS** for signatures, never textbook RSA.
* Hash comparison is constant-time (`hmac.compare_digest`).
* Random values come from the OS CSPRNG (`os.urandom`, `secrets`), never from `random`.
* Secrets are held only in session memory and never logged. Errors never show stack traces.
* Model files are loaded only from the project folder, because pickles can execute code.
* This is a learning tool, not an audited product. Real systems also need key management, secure storage and transport security.

### Credits and inspiration
These two open-source projects were used **only as a feature checklist**. No code, file structure, function names,
text or UI layout was copied; CryptoShield's architecture, dataset generator, features and interface are original.

* **LearnCrypt** by *kamezamw*: <https://github.com/kamezamw/learncrypt>.
  A Streamlit crypto-learning app with classical ciphers, AES/RSA/SHA-256, cryptanalysis and a benchmark.
* **password-strength-ml** by *abdulkadri05*: <https://github.com/abdulkadri05/password-strength-ml>.
  An ML password strength classifier.

### Built with
Python · Streamlit · cryptography · hashlib · scikit-learn · joblib · pandas · NumPy · matplotlib · pytest
""")

````

## `views/ai_password.py`

````python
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

````

## `views/classical.py`

````python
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

````

## `views/cryptanalysis.py`

````python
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

````

## `views/home.py`

````python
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

````

## `views/modern_crypto.py`

````python
import base64

import streamlit as st

from ai import predictor
from core import aes_module as aes
from core import hashing
from core.errors import InvalidInputError
from core import rsa_module as rsa
from ui.models import password_model
from ui.theme import KIND_BY_LABEL, badges, guarded, how_it_works, page, section

page("Cryptography", "Modern Crypto",
     "Industry-standard algorithms through the audited `cryptography` library and Python's `hashlib`.")

tab_aes, tab_rsa, tab_hash = st.tabs(["AES-256-GCM", "RSA-2048", "Hashing"])


def password_check(pw: str) -> None:
    """AI link: rate the password the user is about to encrypt with."""
    if not pw:
        return
    model, _ = password_model()
    with guarded("Password analysis"):
        v = predictor.analyze(pw, model)
        badges((f"AI verdict: {v.label} ({v.confidence:.0%})", KIND_BY_LABEL[v.label]),
               (f"Estimated offline crack time: {v.crack_time}", "info"))
        if v.is_weak:
            st.warning("This password is **weak**. Anyone who steals the ciphertext can guess it quickly, "
                       "and AES-256 does not help if the password is guessable. " + v.tips[0],
                       icon=":material/warning:")


# ============================================================== AES
with tab_aes:
    how_it_works("""
**AES (Advanced Encryption Standard)** is a symmetric block cipher: the **same key** encrypts and decrypts.
It works on 128-bit blocks through 14 rounds (for 256-bit keys) of substitution, row shifting, column mixing and key addition.

**GCM mode** turns AES into *authenticated encryption*. It produces the ciphertext **and a 16-byte tag**.
On decryption the tag is checked first; if the password is wrong **or a single bit changed**, decryption is refused.

**From password to key: PBKDF2-HMAC-SHA256.** A password is not a key. We stretch it with a random 16-byte **salt**
and **600,000 iterations** (OWASP recommendation) into a 256-bit key. The salt stops precomputed tables;
the iterations make every guess about 600,000× more expensive for an attacker.

**What we store:** `CSH1 | iterations | salt | nonce | ciphertext+tag`. The salt and nonce are not secret.
The header is also authenticated (AAD), so it cannot be edited either.
""")
    mode_text, mode_file = st.tabs(["Text", "File"])

    with mode_text:
        pw = st.text_input("Password", type="password", key="aes_pw",
                           help="Try 'summer2024' to see the AI warning.")
        password_check(pw)
        iters = st.select_slider("PBKDF2 iterations", options=[100_000, 300_000, 600_000, 1_000_000, 2_000_000],
                                 value=600_000, format_func=lambda v: f"{v:,}")
        c1, c2 = st.columns(2)
        with c1:
            plain = st.text_area("Plaintext", "Transfer 500 EGP to account 1234", height=120)
            if st.button("Encrypt", type="primary", icon=":material/lock:", key="aes_enc"):
                with guarded("Encryption"), st.spinner("Deriving key with PBKDF2..."):
                    token, info = aes.encrypt_text(plain, pw, iters)
                    st.session_state["aes_token"] = token
                    st.session_state["aes_info"] = info
            if "aes_info" in st.session_state:
                i = st.session_state["aes_info"]
                st.success("Encrypted. Copy the Base64 token below.", icon=":material/check_circle:")
                st.code(st.session_state["aes_token"], language=None)
                st.caption(f"salt `{i.salt_hex}` · nonce `{i.nonce_hex}` · {i.iterations:,} iterations · "
                           f"{i.plaintext_len} B plaintext → {i.container_len} B container "
                           f"(36 B header + 16 B tag overhead)")
        with c2:
            token_in = st.text_area("Ciphertext (Base64)", st.session_state.get("aes_token", ""), height=120)
            b1, b2 = st.columns(2)
            if b1.button("Decrypt", icon=":material/lock_open:", key="aes_dec"):
                with guarded("Decryption"), st.spinner("Deriving key and checking the GCM tag..."):
                    st.success("Authentic and decrypted:", icon=":material/verified:")
                    st.code(aes.decrypt_text(token_in, pw), language=None)
            if b2.button("Tamper and decrypt", icon=":material/bug_report:", key="aes_tamper",
                         help="Flips one bit in the ciphertext, then tries to decrypt it."):
                with guarded("Decryption"):
                    blob = bytearray(base64.b64decode(token_in))
                    if len(blob) <= aes.HEADER_LEN:
                        raise InvalidInputError("Encrypt something first.")
                    blob[aes.HEADER_LEN] ^= 0x01
                    st.info("Flipped 1 bit of the first ciphertext byte. Trying to decrypt...", icon=":material/info:")
                    aes.decrypt_text(base64.b64encode(blob).decode(), pw)

    with mode_file:
        fpw = st.text_input("Password", type="password", key="aes_fpw")
        password_check(fpw)
        up = st.file_uploader("Choose any file (max 200 MB)", key="aes_file")
        c1, c2 = st.columns(2)
        if c1.button("Encrypt file", type="primary", icon=":material/lock:", disabled=up is None):
            with guarded("File encryption"), st.spinner("Encrypting..."):
                blob, info = aes.encrypt_bytes(up.getvalue(), fpw)
                st.download_button("Download encrypted file", blob, file_name=up.name + ".csh",
                                   mime="application/octet-stream", icon=":material/download:")
                st.caption(f"{info.plaintext_len:,} B → {info.container_len:,} B")
        if c2.button("Decrypt file", icon=":material/lock_open:", disabled=up is None):
            with guarded("File decryption"), st.spinner("Decrypting..."):
                data = aes.decrypt_bytes(up.getvalue(), fpw)
                name = up.name[:-4] if up.name.endswith(".csh") else up.name + ".decrypted"
                st.success("File is authentic.", icon=":material/verified:")
                st.download_button("Download decrypted file", data, file_name=name, icon=":material/download:")

# ============================================================== RSA
with tab_rsa:
    how_it_works("""
**RSA** is *asymmetric*: a **public key** (share it with anyone) and a **private key** (keep it secret).

**Key generation.** Pick two large primes *p, q*; modulus `n = p·q` (2048 bits). Public exponent `e = 65537`.
Private exponent `d = e⁻¹ mod (p−1)(q−1)`. Security rests on the fact that factoring *n* back into *p, q* is infeasible.

**Encryption (OAEP).** `c = mᵉ mod n` using the **public** key; only the private key can compute `m = cᵈ mod n`.
OAEP adds random padding, so encrypting the same message twice gives different ciphertexts. Raw "textbook" RSA would be deterministic and malleable.
Limit: 2048-bit OAEP-SHA256 encrypts at most **190 bytes**, which is why real systems encrypt an AES key with RSA (hybrid).

**Signatures (PSS).** Hash the message with SHA-256 and "encrypt" the hash with the **private** key.
Anyone verifies with the **public** key. Changing one character of the message changes the hash, so verification fails.
This proves *integrity* and *authenticity*.
""")
    section("Key pair", step="1")
    k1, k2 = st.columns([1, 2])
    bits = k1.selectbox("Key size", rsa.ALLOWED_SIZES, index=0, format_func=lambda b: f"{b}-bit")
    protect = k2.text_input("Optional passphrase to encrypt the private key PEM", type="password", key="rsa_pp")
    if st.button("Generate key pair", type="primary", icon=":material/key:"):
        with guarded("Key generation"), st.spinner(f"Finding two {bits // 2}-bit primes..."):
            kp = rsa.generate_keypair(bits, protect or None)
            st.session_state.update(rsa_pub=kp.public_pem, rsa_priv=kp.private_pem)
    pub = st.text_area("Public key (PEM)", st.session_state.get("rsa_pub", ""), height=120)
    priv = st.text_area("Private key (PEM)", st.session_state.get("rsa_priv", ""), height=120,
                        help="Keep this secret. In a real system it would never leave your device.")
    if pub:
        with guarded("Reading key"):
            st.json(rsa.key_details(pub), expanded=False)

    section("Encrypt and decrypt", step="2", note="RSA-OAEP")
    e1, e2 = st.columns(2)
    with e1:
        msg = st.text_area("Message", "Meet at gate 3", key="rsa_msg", height=90)
        hybrid = st.toggle("Hybrid mode (RSA + AES) for long messages")
        if st.button("Encrypt with public key", icon=":material/lock:"):
            with guarded("RSA encryption"):
                st.session_state["rsa_ct"] = (rsa.hybrid_encrypt if hybrid else rsa.encrypt)(msg, pub)
                st.session_state["rsa_hybrid"] = hybrid
        if "rsa_ct" in st.session_state:
            st.code(st.session_state["rsa_ct"], language=None)
    with e2:
        ct_in = st.text_area("RSA ciphertext (Base64)", st.session_state.get("rsa_ct", ""), height=90)
        if st.button("Decrypt with private key", icon=":material/lock_open:"):
            with guarded("RSA decryption"):
                fn = rsa.hybrid_decrypt if st.session_state.get("rsa_hybrid") else rsa.decrypt
                st.success("Decrypted:", icon=":material/verified:")
                st.code(fn(ct_in, priv, protect or None), language=None)

    section("Digital signature", step="3", note="RSA-PSS")
    s1, s2 = st.columns(2)
    with s1:
        smsg = st.text_area("Message to sign", "I, Omar, approve invoice #1042 for 3,000 EGP.", key="rsa_smsg", height=90)
        if st.button("Sign with private key", icon=":material/draw:"):
            with guarded("Signing"):
                st.session_state["rsa_sig"] = rsa.sign(smsg, priv, protect or None)
        if "rsa_sig" in st.session_state:
            st.code(st.session_state["rsa_sig"], language=None)
    with s2:
        vmsg = st.text_area("Message to verify (edit one character to test)", smsg, height=90)
        vsig = st.text_area("Signature (Base64)", st.session_state.get("rsa_sig", ""), height=90)
        if st.button("Verify with public key", icon=":material/verified_user:"):
            with guarded("Verification"):
                if rsa.verify(vmsg, vsig, pub):
                    st.success("Signature VALID: message is unchanged and was signed by the private-key owner.",
                               icon=":material/verified:")
                else:
                    st.error("Signature INVALID: the message, signature or key does not match.",
                             icon=":material/gpp_bad:")

# ============================================================== HASHING
with tab_hash:
    how_it_works("""
A **hash function** maps any input to a fixed-size **digest** (SHA-256 → 256 bits = 64 hex characters).
It is **not encryption**: there is no key and no way back.

Properties that make it useful:
* **Deterministic**: same input → same digest.
* **Pre-image resistant**: from a digest you cannot find the input.
* **Collision resistant**: you cannot find two inputs with the same digest.
* **Avalanche effect**: changing 1 input bit flips ~50% of output bits.

**Uses:** file integrity (download checksums), digital signatures (sign the hash), and, with a salt and slow
KDF, password storage. **SHA-256** and **SHA-512** are both SHA-2; SHA-512 uses 64-bit words and is often faster on 64-bit CPUs.
MD5 and SHA-1 are broken (practical collisions) and shown only for comparison.
**HMAC** adds a secret key, so only key holders can produce a valid tag.
""")
    algo = st.radio("Algorithm", list(hashing.ALGORITHMS), horizontal=True)
    note = hashing.ALGORITHMS[algo][1]
    badges((note, "bad" if algo in hashing.INSECURE else "ok"))

    h1, h2, h3, h4 = st.tabs(["Hash text", "Hash file", "Verify", "Avalanche demo"])
    with h1:
        t = st.text_area("Text", "CryptoShield", key="hash_t")
        st.code(hashing.hash_text(t, algo), language=None)
        st.caption("The digest updates as you type. Change one letter and watch it change completely.")
        key = st.text_input("HMAC-SHA256 key (optional)", type="password", key="hmac_k")
        if key:
            st.markdown("**HMAC-SHA256**")
            st.code(hashing.hmac_text(t, key), language=None)
    with h2:
        f = st.file_uploader("File to hash", key="hash_f")
        if f is not None:
            with guarded("File hashing"):
                st.code(hashing.hash_stream(f, algo), language=None)
                st.caption(f"{f.size:,} bytes hashed in 1 MB chunks. Compare with the checksum the publisher gives you.")
    with h3:
        vm = st.text_area("Message", "CryptoShield", key="hash_vm")
        vh = st.text_input("Expected digest (hex)", key="hash_vh",
                           placeholder="Paste a digest, e.g. from the 'Hash text' tab")
        if st.button("Verify", icon=":material/rule:"):
            with guarded("Verification"):
                if hashing.verify_digest(hashing.hash_text(vm, algo), vh):
                    st.success(f"MATCH: the message produces this {algo} digest.", icon=":material/verified:")
                else:
                    st.error("NO MATCH: the message was modified, the digest is wrong, or a different algorithm was used.",
                             icon=":material/gpp_bad:")
                st.caption("Comparison uses `hmac.compare_digest` (constant time) to avoid timing leaks.")
    with h4:
        a = st.text_input("Message A", "Pay Omar 100 EGP", key="av_a")
        b = st.text_input("Message B (change one character)", "Pay Omar 900 EGP", key="av_b")
        da, db = hashing.hash_text(a, algo), hashing.hash_text(b, algo)
        diff, total = hashing.bit_difference(da, db)
        st.code(f"A: {da}\nB: {db}", language=None)
        st.metric("Output bits that changed", f"{diff} / {total}", f"{diff / total:.1%} (ideal ≈ 50%)",
                  delta_color="off", border=False)
        st.progress(diff / total)

````

## `views/performance.py`

````python
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from core import benchmark
from ui.theme import BRASS, INFO, OK, how_it_works, page, section, style_axes, style_legend

page("Evaluation", "Performance",
     "Every algorithm timed on identical 1 KB, 100 KB and 1 MB inputs on this machine (median of several runs).")

how_it_works("""
* **AES-GCM** runs in hardware (AES-NI instructions) and reaches gigabytes per second.
* **RSA** is about 1,000× slower per operation, so it never encrypts bulk data. The hybrid row shows RSA wrapping one
  AES key plus AES doing the bulk work, which is why its cost barely grows with size.
* **RSA signing** first hashes the data with SHA-256, then performs one private-key operation.
* **SHA-512** can beat SHA-256 on 64-bit CPUs (64-bit words), unless the CPU has SHA-256 hardware extensions.
* **Classical ciphers** are pure Python loops: slow *and* insecure.
* **PBKDF2** is slow **on purpose**: 600,000 iterations cost the attacker the same time for every single password guess.
""")


if st.button("Run full benchmark", type="primary", icon=":material/speed:"):
    bar = st.progress(0.0, text="Starting...")
    rows = benchmark.bench_all(progress=lambda f, t: bar.progress(f, text=t))
    bar.empty()
    with st.spinner("Timing PBKDF2 and RSA operations..."):
        st.session_state["bench"] = (rows, benchmark.bench_pbkdf2(), benchmark.bench_rsa_ops())

if "bench" in st.session_state:
    rows, pbkdf2, rsa_ops = st.session_state["bench"]
    df = pd.DataFrame(rows)
    section("Time per operation", note="milliseconds, median")
    pivot = df.pivot(index="algorithm", columns="input", values="ms")[list(benchmark.SIZES)]
    st.dataframe(pivot.style.format("{:.3f}"))

    fig, ax = plt.subplots(figsize=(10, 4.6), dpi=150)
    pivot.plot.barh(ax=ax, logx=True, color=[INFO, OK, BRASS], width=0.78)
    ax.set_xlabel("milliseconds (log scale)"); ax.set_ylabel("")
    style_axes(fig, ax)
    ax.grid(axis="y", visible=False); ax.grid(axis="x", color="#1E2D45", linewidth=0.8)
    style_legend(ax)
    fig.tight_layout()
    st.pyplot(fig)

    section("Throughput on 1 MB", note="MB per second")
    st.bar_chart(df[df["input"] == "1 MB"].set_index("algorithm")["MB/s"], color=BRASS, horizontal=True)

    c1, c2 = st.columns(2)
    with c1:
        section("PBKDF2 cost")
        st.dataframe(pd.DataFrame(pbkdf2), hide_index=True)
        st.caption("At 600k iterations an attacker with one CPU core tests only ~10 passwords per second.")
    with c2:
        section("RSA-2048 operations")
        st.dataframe(pd.DataFrame(rsa_ops), hide_index=True)
        st.caption("Public-key operations (encrypt/verify) are fast because e = 65537 is small; "
                   "private-key operations use the huge exponent d.")
    st.download_button("Download results (CSV)", df.to_csv(index=False), "benchmark.csv", icon=":material/download:")
else:
    st.info("Press **Run full benchmark**. It takes a few seconds.", icon=":material/info:")

````

## `views/phishing.py`

````python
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

````

## `views/test_results.py`

````python
"""Run the real pytest suite from the GUI and display the results.

pytest runs in a separate process (subprocess) so a crashing test cannot take
the app down, and writes a JUnit XML report we parse into a table.
"""
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd
import streamlit as st

from ui.theme import BAD, OK, badges, page, section

ROOT = Path(__file__).resolve().parents[1]

page("Evaluation", "Test Results",
     "Runs the project's pytest suite live: known test vectors, round trips, wrong keys, tampered data, "
     "invalid input and ML quality checks.")

CATEGORY = {
    "test_classical": "Classical ciphers", "test_aes": "AES-256-GCM", "test_rsa": "RSA",
    "test_hashing": "Hashing", "test_cryptanalysis": "Cryptanalysis", "test_ai": "AI models",
}


def run_pytest() -> tuple[pd.DataFrame, float, str]:
    with tempfile.TemporaryDirectory() as tmp:
        xml_path = Path(tmp) / "report.xml"
        t0 = time.perf_counter()
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "tests", "-q", "-p", "no:cacheprovider", f"--junitxml={xml_path}"],
            cwd=ROOT, capture_output=True, text=True, timeout=600)
        elapsed = time.perf_counter() - t0
        if not xml_path.exists():
            raise RuntimeError(proc.stdout[-2000:] + proc.stderr[-2000:])
        rows = []
        for case in ET.parse(xml_path).getroot().iter("testcase"):
            module = case.get("classname", "").split(".")[-1]
            failure = case.find("failure") if case.find("failure") is not None else case.find("error")
            skipped = case.find("skipped") is not None
            rows.append({
                "status": "SKIP" if skipped else ("FAIL" if failure is not None else "PASS"),
                "area": CATEGORY.get(module, module),
                "test": case.get("name", ""),
                "seconds": round(float(case.get("time", 0)), 3),
                "detail": (failure.get("message", "")[:200] if failure is not None else ""),
            })
    return pd.DataFrame(rows), elapsed, proc.stdout[-3000:]


if st.button("Run all tests", type="primary", icon=":material/play_arrow:"):
    with st.spinner("Running pytest (about 5-20 seconds)..."):
        try:
            st.session_state["tests"] = run_pytest()
        except subprocess.TimeoutExpired:
            st.error("The test run took longer than 10 minutes and was stopped.")
        except Exception as e:  # pytest missing, collection error, ...
            st.error("Could not run pytest. Is it installed (`pip install -r requirements.txt`)?")
            with st.expander("Details"):
                st.code(str(e)[-3000:], language=None)

if "tests" in st.session_state:
    df, elapsed, log = st.session_state["tests"]
    passed, failed = int((df.status == "PASS").sum()), int((df.status == "FAIL").sum())
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Tests", len(df))
    c2.metric("Passed", passed)
    c3.metric("Failed", failed)
    c4.metric("Duration", f"{elapsed:.1f} s")
    badges((f"{passed / len(df):.0%} pass rate", "ok" if failed == 0 else "bad"))

    summary = df.groupby("area").status.value_counts().unstack(fill_value=0)
    section("By area")
    st.dataframe(summary)

    only_fail = st.toggle("Show failures only", value=False)
    view = df[df.status != "PASS"] if only_fail else df
    st.dataframe(
        view.style.map(lambda s: f"color:{OK}; font-weight:600" if s == "PASS" else f"color:{BAD}; font-weight:600",
                       subset=["status"]),
        hide_index=True, height=520)
    with st.expander("Raw pytest output"):
        st.code(log, language=None)
else:
    st.info("Press **Run all tests**. You can also run them in a terminal with `python -m pytest -v`.",
            icon=":material/info:")

````
