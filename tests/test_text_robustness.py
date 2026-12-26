"""Throw random text at the tokenizer. Whatever arrives, the positions must stay correct."""

import random

import pytest

from spam_detector.text import extract_features, tokenize

ALPHABET = "aZ é'’!£$09 .,-+/:@#\n\tßШж汉字👋🏽\u200b\u0301𝗙www.com"


@pytest.mark.parametrize("seed", range(50))
def test_positions_are_ordered_and_inside_the_text(seed):
    rng = random.Random(seed)
    text = "".join(rng.choice(ALPHABET) for _ in range(rng.randint(0, 300)))
    end = 0
    for token in tokenize(text):
        assert end <= token.start < token.end <= len(text)
        end = token.end


@pytest.mark.parametrize("seed", range(50))
def test_pairs_join_neighbours(seed):
    rng = random.Random(seed)
    text = "".join(rng.choice(ALPHABET) for _ in range(rng.randint(0, 300)))
    pairs = [f for f in extract_features(text) if len(f.tokens) == 2]
    assert len(pairs) == max(0, len(tokenize(text)) - 1)
