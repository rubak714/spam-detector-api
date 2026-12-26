"""Train, choose and evaluate the spam model.

Every choice (settings, threshold) is made by cross-validation on training messages. The test
messages are scored once, at the end, by the model and by one trained on the 2011 messages alone.
"""

import json
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline

from . import data as dataset
from .data import Dataset
from .model import MODEL_PATH, SpamModel
from .text import analyze_tokens, analyze_with_pairs

REPORT_PATH = Path("reports/metrics.json")
MAX_FALSE_ALARM_RATE = 0.005
CV = StratifiedKFold(n_splits=5, shuffle=True, random_state=dataset.SEED)
GRID = {
    "tfidf__analyzer": [analyze_tokens, analyze_with_pairs],
    "classifier__alpha": [0.1, 0.01],
}


def choose_threshold(normal_probabilities: list[np.ndarray]) -> float:
    """The lowest threshold that keeps false alarms rare in every collection of normal messages.

    A rate per collection does not depend on how much spam happens to be in the training mix,
    which precision does.
    """
    limits = []
    for probabilities in normal_probabilities:
        allowed = int(len(probabilities) * MAX_FALSE_ALARM_RATE)
        highest_accepted = np.sort(probabilities)[-1 - allowed]
        limits.append(np.nextafter(highest_accepted, 1))
    # Never call a message spam that is more likely normal, however well the training data separates.
    return float(max(*limits, 0.5))


def merge(collections: list[Dataset]) -> tuple[list[str], np.ndarray, np.ndarray]:
    """All texts and labels in one list, and the number of the collection each one came from."""
    texts = [t for c in collections for t in c.texts]
    labels = np.array([y for c in collections for y in c.labels])
    source = np.repeat(np.arange(len(collections)), [len(c) for c in collections])
    return texts, labels, source


def judge_unseen(pipeline: Pipeline, texts: list[str], labels: np.ndarray) -> np.ndarray:
    """Spam probabilities from cross-validation: no message is judged by a model that saw it."""
    return cross_val_predict(pipeline, texts, labels, cv=CV, method="predict_proba", n_jobs=-1)[
        :, 1
    ]


def fit(collections: list[Dataset]) -> SpamModel:
    texts, labels, source = merge(collections)
    pipeline = Pipeline(
        [
            ("tfidf", TfidfVectorizer(sublinear_tf=True, min_df=2)),
            ("classifier", LogisticRegression(max_iter=2000)),
        ]
    )
    search = GridSearchCV(pipeline, GRID, scoring="average_precision", cv=CV, n_jobs=-1)
    search.fit(texts, labels)
    out_of_fold = judge_unseen(search.best_estimator_, texts, labels)
    threshold = choose_threshold(
        [
            out_of_fold[normal]
            for s in set(source)
            if (normal := (source == s) & (labels == 0)).any()
        ]
    )
    cross_validation = [
        {
            "features": params["tfidf__analyzer"].__name__,
            "alpha": params["classifier__alpha"],
            "average_precision": round(float(ap), 4),
        }
        for params, ap in zip(
            search.cv_results_["params"], search.cv_results_["mean_test_score"], strict=True
        )
    ]
    return SpamModel(
        pipeline=search.best_estimator_,
        threshold=threshold,
        metrics={"cross_validation": cross_validation, "threshold": round(threshold, 4)},
    )


def score(labels, predictions) -> dict:
    labels, predictions = np.array(labels, bool), np.array(predictions, bool)
    caught = int((labels & predictions).sum())
    result = {
        "spam": int(labels.sum()),
        "spam_caught": caught,
        "normal": int((~labels).sum()),
        "false_alarms": int((~labels & predictions).sum()),
    }
    if labels.any():
        result["recall"] = round(caught / result["spam"], 4)
    if labels.any() and not labels.all():
        result["precision"] = round(caught / max(int(predictions.sum()), 1), 4)
    return result


def evaluate(model: SpamModel, tests: dict[str, Dataset]) -> dict:
    return {
        name: score(test.labels, np.array(model.probabilities(test.texts)) >= model.threshold)
        for name, test in tests.items()
    }


def main() -> None:
    collections = dataset.load_collections()
    model = fit(list(collections.train.values()))
    only_2011 = fit([collections.train["messages_2011"]])
    model.metrics |= {
        "max_false_alarm_rate": MAX_FALSE_ALARM_RATE,
        "training_messages": {name: len(d) for name, d in collections.train.items()},
        "test": evaluate(model, collections.tests),
        "test_when_trained_on_2011_only": evaluate(only_2011, collections.tests),
    }
    model.save()
    REPORT_PATH.parent.mkdir(exist_ok=True)
    REPORT_PATH.write_text(json.dumps(model.metrics, indent=2) + "\n")
    print(json.dumps(model.metrics, indent=2))
    print(f"\nSaved {MODEL_PATH} and {REPORT_PATH}")


if __name__ == "__main__":
    main()
