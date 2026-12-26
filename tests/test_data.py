import io
import urllib.error

import pytest

from spam_detector import data as dataset
from spam_detector.data import (
    Dataset,
    deduplicate,
    fill_placeholders,
    is_bare_code,
    load_gateway_phishing,
    parse,
    split,
    without_copies,
)


def test_parse_keeps_quotes_and_later_tabs():
    data = parse('ham\t"Hi" he said\nspam\tWin\tnow\r\n')
    assert data == Dataset(['"Hi" he said', "Win\tnow"], [0, 1])


def test_parse_names_the_bad_line():
    with pytest.raises(ValueError, match="line 2"):
        parse("ham\tok\nnot a record\n")


def test_deduplicate_merges_messages_that_differ_only_in_digits_and_case():
    data = Dataset(["Call 0900 now!", "call 0911 NOW", "Lunch?"], [1, 1, 0])
    assert deduplicate(data) == Dataset(["Call 0900 now!", "Lunch?"], [1, 0])


def test_deduplicate_drops_contradictory_labels():
    assert deduplicate(Dataset(["ok", "OK", "bye"], [0, 1, 0])) == Dataset(["bye"], [0])


def test_deduplicate_keeps_different_messages_without_letters():
    assert len(deduplicate(Dataset([":-)", ":-(", ":-)"], [0, 0, 0]))) == 2


def test_split_keeps_the_spam_share_and_shares_no_message(messages):
    train_set, test_set = split(messages)
    assert train_set.spam_share == pytest.approx(test_set.spam_share, abs=0.02)
    assert not set(train_set.texts) & set(test_set.texts)


def test_placeholders_do_not_give_scams_away():
    text = "<NAMED_ENTITY>: pay by <DATE_TIME> at <URL> or call <PHONE_NUMBER>"
    assert fill_placeholders(text) == (": pay by at http://link.example or call 07000000000")


def test_without_copies_drops_near_copies_of_other_collections():
    data = Dataset(["Call 0900 now!", "Lunch?"], [1, 0])
    assert without_copies(data, [Dataset(["CALL 0911 now"], [1])]) == Dataset(["Lunch?"], [0])


def test_gateway_phishing_keeps_one_message_per_opening(tmp_path, monkeypatch):
    monkeypatch.setattr(dataset, "MODERN", tmp_path)
    (tmp_path / "gateway_phishing.csv").write_text(
        "message\nPay the fee for your parcel\nPay the fee now or lose your parcel\n"
        "Zahlen Sie jetzt die Gebuehr\nYour account has been locked\n"
    )
    assert load_gateway_phishing().texts == [
        "Pay the fee for your parcel",
        "Your account has been locked",
    ]


def test_bare_code_is_not_a_scam_report():
    assert is_bare_code("482913 is your Amazon OTP. Do not share it.")
    assert not is_bare_code("Your code is 482913. Not you? Visit http://link.example")
    assert not is_bare_code("Your parcel is waiting for the fee")


def busy_server(monkeypatch, code, failures):
    calls = []

    def urlopen(url, timeout):
        calls.append(url)
        if len(calls) <= failures:
            raise urllib.error.HTTPError(url, code, "no", {}, None)
        return io.BytesIO(b"messages")

    monkeypatch.setattr(dataset.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(dataset.time, "sleep", lambda seconds: None)
    return calls


def test_download_tries_again_when_the_server_is_busy(monkeypatch):
    calls = busy_server(monkeypatch, 503, failures=2)
    assert dataset.fetch("http://example") == b"messages"
    assert len(calls) == 3


@pytest.mark.parametrize(("code", "expected_calls"), [(503, 4), (404, 1)])
def test_download_gives_up(monkeypatch, code, expected_calls):
    calls = busy_server(monkeypatch, code, failures=99)
    with pytest.raises(urllib.error.HTTPError):
        dataset.fetch("http://example")
    assert len(calls) == expected_calls


def test_links_go_into_normal_messages_only():
    data = Dataset(["see you soon"] * 400 + ["win a prize"] * 400, [0] * 400 + [1] * 400)
    linked = ["http" in text for text in dataset.with_links(data, 0.1).texts]
    assert 20 <= sum(linked[:400]) <= 60
    assert not any(linked[400:])
