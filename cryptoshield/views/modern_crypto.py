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
