"""The saved model: a TF-IDF plus logistic regression pipeline and its decision threshold."""

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import joblib
import sklearn
from sklearn.pipeline import Pipeline

from .text import Token, extract_features

MODEL_PATH = Path("models/spam_detector.joblib")


@dataclass(frozen=True)
class WordScore:
    text: str
    start: int
    end: int
    score: float


@dataclass(frozen=True)
class Explanation:
    """Log-odds of spam, as ``baseline`` plus the sum of the word scores."""

    baseline: float
    words: list[WordScore]


@dataclass
class SpamModel:
    pipeline: Pipeline
    threshold: float
    metrics: dict = field(default_factory=dict)
    sklearn_version: str = sklearn.__version__

    def probabilities(self, texts: list[str]) -> list[float]:
        return self.pipeline.predict_proba(texts)[:, 1].tolist()

    def explain(self, text: str) -> Explanation:
        """Share the model's log-odds out over the words of ``text``.

        The model is linear, so each feature contributes exactly ``tfidf * weight``. A feature that
        occurs several times is shared between its occurrences, and a word pair between its two
        words. Nothing is approximated: the scores add up to the model's own output.
        """
        vectorizer, classifier = self.pipeline["tfidf"], self.pipeline["classifier"]
        row = vectorizer.transform([text])
        weights = classifier.coef_[0]
        contribution = {
            int(i): value * weights[i] for i, value in zip(row.indices, row.data, strict=True)
        }

        features = extract_features(text)
        occurrences = Counter(f.name for f in features)
        scores: dict[Token, float] = defaultdict(float)
        for feature in features:
            index = vectorizer.vocabulary_.get(feature.name)
            if index is None:
                continue
            share = contribution[index] / occurrences[feature.name] / len(feature.tokens)
            for token in feature.tokens:
                scores[token] += share

        words = [WordScore(text[t.start : t.end], t.start, t.end, s) for t, s in scores.items()]
        return Explanation(
            baseline=float(classifier.intercept_[0]), words=sorted(words, key=lambda w: w.start)
        )

    def save(self, path: Path = MODEL_PATH) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self, path, compress=3)


def load_model(path: Path = MODEL_PATH) -> SpamModel:
    """Load a model written by ``SpamModel.save``. Only load files you trained yourself:
    unpickling an untrusted file can run arbitrary code."""
    if not path.exists():
        raise FileNotFoundError(f"{path} is missing. Run: python -m spam_detector.train")
    model = joblib.load(path)
    if model.sklearn_version != sklearn.__version__:
        raise RuntimeError(
            f"{path} was trained with scikit-learn {model.sklearn_version}, but "
            f"{sklearn.__version__} is installed. Run: python -m spam_detector.train"
        )
    return model
