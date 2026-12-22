# CryptoShield

**A cryptography and AI security workbench with a Streamlit GUI.**

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-F7931E?logo=scikitlearn&logoColor=white)
![Tests](https://img.shields.io/badge/tests-96%20passing-brightgreen)

It implements classical ciphers by hand, modern cryptography (AES-256-GCM, RSA-2048, SHA-256/512), a cryptanalysis lab, and an **AI Password Strength Analyzer** (Random Forest) that is wired into AES encryption. A bonus phishing-message detector is included. 96 pytest tests cover success and failure cases, and they can be run from inside the app.

The application lives in the [`cryptoshield/`](./cryptoshield) folder.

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

## Setup

Requires **Python 3.11 or newer**.

**Windows, quickest:** double-click `run.bat` inside `cryptoshield/`. It creates the environment on the first run, installs the packages and opens the app in your browser. Keep its window open while you use the app.

**By hand, any platform:**

```bash
cd cryptoshield
python -m venv .venv
# Windows:        .venv\Scripts\activate
# macOS / Linux:  source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The browser opens at http://localhost:8501.

Other useful commands, from inside `cryptoshield/`:

```bash
python -m pytest -v            # run all 96 tests
python -m ai.train_model       # retrain the password model, print metrics
python -m ai.dataset           # export the generated dataset to ai/password_dataset.csv
```

The model files are not committed. The app trains them automatically on first start (about 3 seconds) and saves a compatible file.

## Project structure

```
cryptoshield/
├── app.py                  # entry point, grouped sidebar navigation
├── views/                  # one Streamlit script per page
├── core/                   # crypto engine: no GUI code, fully unit-tested
│   ├── classical.py        # Caesar, Vigenère, Playfair + step traces
│   ├── aes_module.py       # AES-256-GCM + PBKDF2, text and file container format
│   ├── rsa_module.py       # RSA keys, OAEP, PSS, hybrid
│   ├── hashing.py          # SHA family, HMAC, constant-time verify, avalanche
│   ├── cryptanalysis.py    # brute force, frequency analysis, IoC, Vigenère crack
│   ├── benchmark.py        # performance measurements
│   └── errors.py           # user-safe exception types
├── ai/
│   ├── vocab.py            # built-in word and common-password lists
│   ├── dataset.py          # labelled password generator
│   ├── features.py         # 18 features + crack-time estimate + tips
│   ├── train_model.py      # Random Forest training and evaluation
│   ├── predictor.py        # load model, analyse, generate passwords
│   └── phishing.py         # bonus message classifier
├── ui/                     # design system, friendly errors, cached models
├── static/                 # bundled fonts and generated SVG patterns
├── tests/                  # pytest suite
└── assets/logo.svg
```

## Security notes

* Classical ciphers are for teaching only; the Cryptanalysis Lab breaks them.
* AES-GCM is authenticated: a wrong password and modified data both fail the tag check, and no plaintext is released. The header (iterations, salt, nonce) is authenticated as associated data, so it cannot be downgraded.
* RSA uses OAEP and PSS padding, never textbook RSA or PKCS#1 v1.5.
* Randomness comes from `os.urandom` / `secrets`. Digest comparison uses `hmac.compare_digest`.
* Passwords and keys stay in session memory; nothing is logged or written to disk by the app.
* Only the project's own `.joblib` files are loaded, since pickles can execute code.

## Known limitations

* The password model's test split comes from the same generator as its training data, so the reported accuracy is optimistic. The vocabulary is small, so passphrases made from words outside it are treated as random.
* The phishing model is trained on synthetic templates. A separate hand-written set of 22 messages gives a more honest estimate of about 95%.
* Crack-time figures are order-of-magnitude estimates for an offline attack at 10¹⁰ guesses per second.

## Credits and inspiration

Two open-source projects inspired the **feature checklist only**. No code, file structure, function names, text or UI layout was reused; the architecture, dataset generator, feature set and interface here are original.

* [LearnCrypt](https://github.com/kamezamw/learncrypt) by kamezamw
* [password-strength-ml](https://github.com/abdulkadri05/password-strength-ml) by abdulkadri05

---

University course project. Built with Python and Streamlit.
