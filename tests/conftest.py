import pytest
from fastapi.testclient import TestClient

from spam_detector.api import app
from spam_detector.data import Dataset
from spam_detector.train import train

PRIZES = ["cash", "holiday", "phone", "voucher", "ringtone", "car", "camera", "ticket"]
FRIENDS = ["Sam", "Priya", "Tom", "Mina", "Leo", "Ana", "Omar", "Jo"]
PLACES = ["station", "library", "office", "cafe", "gym", "park"]


@pytest.fixture(scope="session")
def messages() -> Dataset:
    """A small invented corpus, so tests need neither the real data nor a saved model."""
    spam = [
        f"WINNER! Claim your free {p} prize now, {verb} 09061701461 or visit www.win-{p}.com"
        for p in PRIZES
        for verb in ("call", "ring", "text", "phone", "dial")
    ]
    ham = [
        f"Hey {f}, are you still at the {p}? See you {when}"
        for f in FRIENDS
        for p in PLACES
        for when in ("later", "at lunch", "tomorrow", "tonight")
    ]
    return Dataset(spam + ham, [1] * len(spam) + [0] * len(ham))


@pytest.fixture(scope="session")
def model(messages):
    return train(messages)


@pytest.fixture(scope="session")
def client(model, tmp_path_factory):
    path = tmp_path_factory.mktemp("model") / "model.joblib"
    model.save(path)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("spam_detector.api.MODEL_PATH", path)
        with TestClient(app) as test_client:
            yield test_client
