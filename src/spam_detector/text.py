"""Turn a message into model features, remembering where each one came from.

Spam rarely reuses the same link, phone number or prize amount, so those are mapped to shared
placeholder tokens. Every feature keeps the character span it covers, which is what lets the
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


@dataclass(frozen=True)
class Feature:
    name: str
    tokens: tuple[Token, ...]


def tokenize(text: str) -> list[Token]:
    tokens = []
    for match in TOKEN_PATTERN.finditer(text):
        kind = match.lastgroup
        name = match.group().lower().replace("’", "'") if kind == "word" else f"<{kind}>"
        tokens.append(Token(name, match.start(), match.end()))
    return tokens


def extract_features(text: str) -> list[Feature]:
    """Single tokens followed by adjacent pairs."""
    tokens = tokenize(text)
    singles = [Feature(t.feature, (t,)) for t in tokens]
    pairs = [
        Feature(f"{a.feature} {b.feature}", (a, b))
        for a, b in zip(tokens, tokens[1:], strict=False)
    ]
    return singles + pairs


# Analyzers for ``TfidfVectorizer``. They must stay importable: the saved model refers to them.


def analyze_tokens(text: str) -> list[str]:
    return [t.feature for t in tokenize(text)]


def analyze_with_pairs(text: str) -> list[str]:
    return [f.name for f in extract_features(text)]
