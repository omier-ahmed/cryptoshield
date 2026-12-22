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
