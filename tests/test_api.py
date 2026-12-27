from concurrent.futures import ThreadPoolExecutor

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
    assert 0 < client.get("/metrics").json()["threshold"] < 1
    assert "Spam detector" in client.get("/").text


def post_raw(client, path, body):
    return client.post(path, content=body, headers={"Content-Type": "application/json"})


@pytest.mark.parametrize("body", [b'{"text": "hi \\ud800 there"}', b'{"text": "\\udfff"}'])
def test_half_a_character_is_refused(client, body):
    assert post_raw(client, "/predict", body).status_code == 422


def test_bad_number_is_refused(client):
    assert post_raw(client, "/predict", b'{"text": NaN}').status_code == 422


def test_error_does_not_send_the_message_back(client):
    response = client.post("/predict", json={"text": "secret " * 1000})
    assert response.status_code == 422
    assert "secret" not in response.text


def test_huge_request_is_refused(client):
    response = post_raw(client, "/predict", b'{"text": "' + b"a" * 3_000_001 + b'"}')
    assert response.status_code == 413


def test_documentation_lists_every_endpoint(client):
    paths = client.get("/openapi.json").json()["paths"]
    assert set(paths) == {"/predict", "/predict/batch", "/metrics", "/stats", "/health"}


def test_many_requests_at_once_get_their_own_answer(client):
    texts = [SPAM, HAM] * 20
    with ThreadPoolExecutor(8) as pool:
        answers = list(pool.map(lambda t: client.post("/predict", json={"text": t}).json(), texts))
    assert [a["text"] for a in answers] == texts
    assert [a["label"] for a in answers] == ["spam", "ham"] * 20


def test_full_batch_of_escaped_emoji_fits(client):
    message = b'"' + b"\\ud83d\\udc4b" * 2000 + b'"'
    body = b'{"texts": [' + b",".join([message] * 100) + b"]}"
    assert post_raw(client, "/predict/batch", body).status_code == 200


def test_stats_count_messages_but_keep_none(client):
    before = client.get("/stats").json()
    client.post("/predict", json={"text": SPAM})
    client.post("/predict/batch", json={"texts": [HAM, HAM]})
    response = client.get("/stats")
    after = response.json()
    assert after["spam"] - before["spam"] == 1
    assert after["normal"] - before["normal"] == 2
    assert "prize" not in response.text


@pytest.mark.parametrize("path", ["/", "/health"])
def test_browsers_are_told_to_be_careful(client, path):
    headers = client.get(path).headers
    assert headers["x-content-type-options"] == "nosniff"
    assert headers["x-frame-options"] == "DENY"
    assert headers["referrer-policy"] == "no-referrer"


@pytest.mark.parametrize("path", ["/", "/inbox", "/dashboard"])
def test_message_is_shown_as_text_never_as_html(client, path):
    page = client.get(path).text
    assert "innerHTML" not in page


def test_style_sheet_is_served(client):
    assert client.get("/static/style.css").headers["content-type"].startswith("text/css")


def test_strange_address_is_reported_beside_the_verdict(client):
    answer = client.post("/predict", json={"text": "Royal Mail: pay at royalmail-fee.co"}).json()
    assert [w["address"] for w in answer["link_warnings"]] == ["royalmail-fee.co"]
