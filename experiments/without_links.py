"""Does the model read the words, or does it only look for links and phone numbers?

Removes all links and phone numbers from real scam reports that were never used before and asks
again. Run it with: python experiments/without_links.py
"""

import numpy as np

from spam_detector.data import load_collections
from spam_detector.model import SpamModel, load_model
from spam_detector.text import tokenize


def without(text: str, features: set[str]) -> str:
    for token in reversed(tokenize(text)):
        if token.feature in features:
            text = text[: token.start] + text[token.end :]
    return text


def caught(model: SpamModel, texts: list[str]) -> str:
    return f"{np.mean(np.array(model.probabilities(texts)) >= model.threshold):.1%}"


def main() -> None:
    model = load_model()
    texts = load_collections().spare_scams.texts
    print("| Scam reports | Caught |\n|---|---|")
    print(f"| as they are | {caught(model, texts)} |")
    print(f"| without links | {caught(model, [without(t, {'<url>'}) for t in texts])} |")
    both = [without(t, {"<url>", "<phone>"}) for t in texts]
    print(f"| without links and phone numbers | {caught(model, both)} |")


if __name__ == "__main__":
    main()
