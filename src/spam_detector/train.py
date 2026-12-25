"""Train, choose and evaluate the spam model.

Every choice (features, regularisation, threshold) is made by cross-validation on the training
split. The test split is scored once, at the end.
"""

import argparse
import json
from pathlib import Path

import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, confusion_matrix, precision_recall_curve
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline

from . import data as dataset
from .model import MODEL_PATH, SpamModel
from .text import analyze_tokens, analyze_with_pairs

REPORT_PATH = Path("reports/metrics.json")
TARGET_PRECISION = 0.99
CV = StratifiedKFold(n_splits=5, shuffle=True, random_state=dataset.SEED)


def build_pipeline(**tfidf) -> Pipeline:
    return Pipeline(
        [
            ("tfidf", TfidfVectorizer(sublinear_tf=True, **tfidf)),
            ("classifier", LogisticRegression(max_iter=2000)),
        ]
    )


CANDIDATES = {
    "tokens": build_pipeline(analyzer=analyze_tokens),
    "tokens and pairs": build_pipeline(analyzer=analyze_with_pairs),
}
# scikit-learn's own word splitting, for comparison only: explanations need our tokenizer.
REFERENCE = {"scikit-learn default words": build_pipeline()}
GRID = {"classifier__alpha": [1, 0.1, 0.01], "tfidf__min_df": [1, 2]}


def choose_threshold(labels, probabilities, target_precision: float) -> float:
    """The threshold that catches most spam while keeping at least ``target_precision``."""
    precision, recall, thresholds = precision_recall_curve(labels, probabilities)
    allowed = np.flatnonzero(precision[:-1] >= target_precision)
    if len(allowed) == 0:
        raise ValueError(f"no threshold reaches {target_precision:.0%} precision")
    best_recall = recall[allowed].max()
    # Several thresholds can share the best recall; the highest one is the most cautious.
    return float(thresholds[allowed[recall[allowed] == best_recall]].max())


def score(labels, predictions) -> dict:
    tn, fp, fn, tp = (int(n) for n in confusion_matrix(labels, predictions, labels=[0, 1]).ravel())
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return {
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(2 * precision * recall / (precision + recall), 4) if tp else 0.0,
        "accuracy": round((tp + tn) / len(labels), 4),
        "spam_caught": tp,
        "spam_missed": fn,
        "false_alarms": fp,
        "ham_passed": tn,
    }


def train(raw: dataset.Dataset, target_precision: float = TARGET_PRECISION) -> SpamModel:
    clean = dataset.deduplicate(raw)
    train_set, test_set = dataset.split(clean)

    searches = {
        name: GridSearchCV(pipeline, GRID, scoring="average_precision", cv=CV, n_jobs=-1).fit(
            train_set.texts, train_set.labels
        )
        for name, pipeline in (REFERENCE | CANDIDATES).items()
    }
    winner = max(CANDIDATES, key=lambda name: searches[name].best_score_)
    pipeline = searches[winner].best_estimator_

    out_of_fold = cross_val_predict(
        pipeline, train_set.texts, train_set.labels, cv=CV, method="predict_proba", n_jobs=-1
    )[:, 1]
    threshold = choose_threshold(train_set.labels, out_of_fold, target_precision)

    probabilities = pipeline.predict_proba(test_set.texts)[:, 1]
    never_spam = DummyClassifier(strategy="most_frequent").fit(train_set.texts, train_set.labels)
    metrics = {
        "data": {
            "raw_messages": len(raw),
            "raw_spam_share": round(raw.spam_share, 4),
            "after_deduplication": len(clean),
            "train_messages": len(train_set),
            "train_spam_share": round(train_set.spam_share, 4),
            "test_messages": len(test_set),
            "test_spam_share": round(test_set.spam_share, 4),
        },
        "cross_validation": {
            name: {
                "average_precision": round(float(search.best_score_), 4),
                "best_params": search.best_params_,
            }
            for name, search in searches.items()
        },
        "chosen_model": winner,
        "target_precision": target_precision,
        "threshold": round(threshold, 4),
        "test": {
            "average_precision": round(
                float(average_precision_score(test_set.labels, probabilities)), 4
            ),
            "never_spam_baseline": score(test_set.labels, never_spam.predict(test_set.texts)),
            "default_threshold_0.5": score(test_set.labels, probabilities >= 0.5),
            "chosen_threshold": score(test_set.labels, probabilities >= threshold),
        },
    }
    return SpamModel(pipeline=pipeline, threshold=threshold, metrics=metrics)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=dataset.DATA_PATH)
    parser.add_argument("--model", type=Path, default=MODEL_PATH)
    parser.add_argument("--report", type=Path, default=REPORT_PATH)
    parser.add_argument("--target-precision", type=float, default=TARGET_PRECISION)
    args = parser.parse_args()

    model = train(dataset.load(args.data), args.target_precision)
    model.save(args.model)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(model.metrics, indent=2) + "\n")
    print(json.dumps(model.metrics, indent=2))
    print(f"\nSaved {args.model} and {args.report}")


if __name__ == "__main__":
    main()
