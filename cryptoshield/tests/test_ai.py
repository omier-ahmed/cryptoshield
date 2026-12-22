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
