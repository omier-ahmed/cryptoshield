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
