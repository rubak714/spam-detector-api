"""Turn a message into model features, remembering where each one came from.

Spam rarely reuses the same link, phone number or prize amount, so those are mapped to shared
placeholder tokens. Every token keeps the character span it covers, which is what lets the
API point at the exact words behind a prediction.
"""

import re
from dataclasses import dataclass

TOKEN_PATTERN = re.compile(
    r"""
    (?P<url>(?:https?://|www\.)\S+|\b[a-z0-9-]+\.(?:com|net|org|co\.uk|uk|tv|biz|info)\b\S*)
  | (?P<money>[£$€]\s?\d[\d,.]*|\b\d[\d,.]*\s?(?:pounds?|p|ppm|pw)\b)
  | (?P<phone>\+?\d(?:[\s-]?\d){8,}\b)
  | (?P<shortcode>\b\d{4,6}\b)
  | (?P<number>\d+)
  | (?P<word>[^\W\d_]+(?:['’][^\W\d_]+)*)
  | (?P<bang>!)
    """,
    re.VERBOSE | re.IGNORECASE,
)


@dataclass(frozen=True)
class Token:
    feature: str
    start: int
    end: int


def tokenize(text: str) -> list[Token]:
    tokens = []
    for match in TOKEN_PATTERN.finditer(text):
        kind = match.lastgroup
        name = match.group().lower().replace("’", "'") if kind == "word" else f"<{kind}>"
        tokens.append(Token(name, match.start(), match.end()))
    return tokens


def analyze(text: str) -> list[str]:
    """Analyzer for ``TfidfVectorizer``. Must stay importable: the saved model refers to it."""
    return [t.feature for t in tokenize(text)]
