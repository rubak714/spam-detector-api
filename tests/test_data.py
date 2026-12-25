import pytest

from spam_detector.data import Dataset, deduplicate, parse, split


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
