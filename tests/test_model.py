import math

import pytest

from spam_detector.model import load_model
from spam_detector.train import choose_threshold, score


@pytest.mark.parametrize(
    "text",
    [
        "WINNER! Claim your free cash prize, call 09061701461 now now now",
        "Hey Sam, see you at the cafe",
        "completely unseen vocabulary",
        "?!",
    ],
)
def test_word_scores_add_up_to_the_model_output(model, text):
    explanation = model.explain(text)
    log_odds = explanation.baseline + sum(w.score for w in explanation.words)
    assert 1 / (1 + math.exp(-log_odds)) == pytest.approx(model.probabilities([text])[0])


def test_threshold_takes_the_best_recall_at_the_target_precision():
    labels = [0, 0, 1, 0, 1, 1]
    probabilities = [0.1, 0.2, 0.3, 0.6, 0.7, 0.9]
    assert choose_threshold(labels, probabilities, 1.0) == 0.7
    assert choose_threshold(labels, probabilities, 0.75) == 0.3


def test_score_counts_each_kind_of_mistake():
    result = score([1, 1, 1, 0, 0], [1, 1, 0, 1, 0])
    assert (result["precision"], result["recall"]) == (0.6667, 0.6667)
    assert (result["spam_missed"], result["false_alarms"]) == (1, 1)


def test_score_of_never_predicting_spam_is_zero_not_an_error():
    result = score([1, 0, 0], [0, 0, 0])
    assert (result["precision"], result["recall"], result["f1"]) == (0, 0, 0)


def test_refuses_a_model_from_another_scikit_learn(model, tmp_path, monkeypatch):
    path = tmp_path / "old.joblib"
    monkeypatch.setattr(model, "sklearn_version", "0.1")
    model.save(path)
    with pytest.raises(RuntimeError, match="trained with scikit-learn 0.1"):
        load_model(path)


def test_missing_model_says_how_to_make_one(tmp_path):
    with pytest.raises(FileNotFoundError, match="spam_detector.train"):
        load_model(tmp_path / "none.joblib")
