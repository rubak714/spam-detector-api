import math

import numpy as np
import pytest

from spam_detector.model import load_model
from spam_detector.train import choose_threshold, likely_range, score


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


def test_threshold_limits_false_alarms_in_every_collection():
    easy = np.linspace(0, 0.1, 1000)
    hard = np.linspace(0, 0.8, 1000)
    threshold = choose_threshold([easy, hard])
    assert (hard >= threshold).sum() == 5  # 0.5% of 1,000
    assert (easy >= threshold).sum() == 0


def test_threshold_never_flags_a_message_that_is_probably_normal():
    assert choose_threshold([np.array([0.001, 0.002])]) == 0.5


def test_score_counts_each_kind_of_mistake():
    result = score([1, 1, 1, 0, 0], [1, 1, 0, 1, 0])
    assert (result["precision"], result["recall"]) == (0.6667, 0.6667)
    assert (result["spam_caught"], result["false_alarms"]) == (2, 1)


def test_score_leaves_out_what_a_one_sided_collection_cannot_show():
    assert "precision" not in score([1, 1], [1, 0])
    assert "recall" not in score([0, 0], [1, 0])


def test_refuses_a_model_from_another_scikit_learn(model, tmp_path, monkeypatch):
    path = tmp_path / "old.joblib"
    monkeypatch.setattr(model, "sklearn_version", "0.1")
    model.save(path)
    with pytest.raises(RuntimeError, match="trained with scikit-learn 0.1"):
        load_model(path)


def test_missing_model_says_how_to_make_one(tmp_path):
    with pytest.raises(FileNotFoundError, match="spam_detector.train"):
        load_model(tmp_path / "none.joblib")


def test_same_word_twice_shares_the_score(model):
    words = model.explain("prize and prize").words
    scores = [w.score for w in words if w.text == "prize"]
    assert len(scores) == 2


def test_empty_vocabulary_message_gets_the_baseline(model):
    explanation = model.explain("zzz qqq")
    assert explanation.words == []
    assert model.probabilities(["zzz qqq"])[0] == pytest.approx(
        1 / (1 + math.exp(-explanation.baseline))
    )


def test_likely_range_is_wide_for_few_messages():
    assert likely_range(5, 10) == (0.2366, 0.7634)
    low, high = likely_range(500, 1000)
    assert high - low < 0.07


def test_likely_range_of_nothing_does_not_promise_nothing():
    assert likely_range(0, 50)[1] > 0.05
