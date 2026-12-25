"""The saved model: a TF-IDF plus logistic regression pipeline and its decision threshold."""

from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import joblib
import sklearn
from sklearn.pipeline import Pipeline

from .text import tokenize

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

        The model is linear, so each feature contributes exactly ``tfidf * weight``, shared equally
        between its occurrences. The scores add up to the model's own output.
        """
        vectorizer, classifier = self.pipeline["tfidf"], self.pipeline["classifier"]
        contribution = vectorizer.transform([text]).toarray()[0] * classifier.coef_[0]

        tokens = tokenize(text)
        occurrences = Counter(t.feature for t in tokens)
        words = [
            WordScore(
                text=text[t.start : t.end],
                start=t.start,
                end=t.end,
                score=contribution[vectorizer.vocabulary_[t.feature]] / occurrences[t.feature],
            )
            for t in tokens
            if t.feature in vectorizer.vocabulary_
        ]
        return Explanation(baseline=float(classifier.intercept_[0]), words=words)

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
