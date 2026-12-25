import pytest

SPAM = "WINNER! Claim your free cash prize now, call 09061701461 or visit www.win-cash.com"
HAM = "Hey Mina, are you still at the library? See you later"


def test_predicts_spam_and_names_the_words(client):
    body = client.post("/predict", json={"text": SPAM}).json()
    assert body["label"] == "spam"
    assert body["spam_probability"] >= body["threshold"]
    assert 1 <= len(body["spam_words"]) <= 5
    assert all(SPAM[w["start"] : w["end"]] == w["text"] for w in body["words"])


def test_predicts_ham(client):
    assert client.post("/predict", json={"text": HAM}).json()["label"] == "ham"


def test_offsets_refer_to_the_returned_text(client):
    body = client.post("/predict", json={"text": f"   {SPAM}  "}).json()
    assert body["text"] == SPAM
    assert all(body["text"][w["start"] : w["end"]] == w["text"] for w in body["words"])


def test_batch_agrees_with_single_predictions(client):
    batch = client.post("/predict/batch", json={"texts": [SPAM, HAM]}).json()["predictions"]
    for text, item in zip([SPAM, HAM], batch, strict=True):
        single = client.post("/predict", json={"text": text}).json()
        assert item["label"] == single["label"]
        assert item["spam_probability"] == pytest.approx(single["spam_probability"])


@pytest.mark.parametrize(
    ("path", "body"),
    [
        ("/predict", {}),
        ("/predict", {"text": "   "}),
        ("/predict", {"text": "x" * 2001}),
        ("/predict/batch", {"texts": []}),
        ("/predict/batch", {"texts": ["hi"] * 101}),
    ],
)
def test_rejects_bad_input(client, path, body):
    assert client.post(path, json=body).status_code == 422


def test_health_metrics_and_demo_page(client):
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/metrics").json()["test"]["chosen_threshold"]["recall"] > 0
    assert "Spam detector" in client.get("/").text
