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
