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
