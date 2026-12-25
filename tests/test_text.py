import pytest

from spam_detector.text import analyze_with_pairs, tokenize


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Visit www.win.com/now today", ["visit", "<url>", "today"]),
        ("go to prizes.co.uk", ["go", "to", "<url>"]),
        ("WIN £1,000 cash", ["win", "<money>", "cash"]),
        ("costs 150ppm", ["costs", "<money>"]),
        ("call 09061701461", ["call", "<phone>"]),
        ("call 0906 170 1461 now", ["call", "<phone>", "now"]),
        ("text WIN to 87121", ["text", "win", "to", "<shortcode>"]),
        ("see you at 5!", ["see", "you", "at", "<number>", "<bang>"]),
        ("I’m here, don't wait", ["i'm", "here", "don't", "wait"]),
        (":-) ...", []),
    ],
)
def test_tokens(text, expected):
    assert [t.feature for t in tokenize(text)] == expected


def test_spans_point_at_the_original_text():
    text = "Hey 👋 call 09061701461 NOW"
    assert [text[t.start : t.end] for t in tokenize(text)] == ["Hey", "call", "09061701461", "NOW"]


def test_analyzer_adds_adjacent_pairs():
    assert analyze_with_pairs("call me now") == ["call", "me", "now", "call me", "me now"]
