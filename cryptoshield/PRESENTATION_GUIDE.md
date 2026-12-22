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
