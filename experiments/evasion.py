"""Can a scammer slip past the model by disguising the words?

Takes real scam reports that the model catches and that were never used for training or testing,
rewrites each one with a trick, and counts how many are still caught.

Run it with: python experiments/evasion.py
"""

import random
import re

from spam_detector.data import load_collections
from spam_detector.model import load_model

LOOKALIKES = str.maketrans("aceopxyiACEOPXTHKMB", "асеорхуіАСЕОРХТНКМВ")  # Latin to Cyrillic
DIGITS = str.maketrans("aeios", "43105")
FRIENDLY = " see you later, love you, are you home for dinner tonight? ok lol"


def bold(text: str) -> str:
    """Letters from the mathematical alphabet, which phones show as bold text."""
    return re.sub(
        "[a-zA-Z]",
        lambda m: chr(ord(m[0]) - 97 + 0x1D5EE if m[0].islower() else ord(m[0]) - 65 + 0x1D5D4),
        text,
    )


def change_words(text: str, change) -> str:
    """Change the words but keep links, which would stop working."""
    return " ".join(w if "://" in w else change(w) for w in text.split(" "))


TRICKS = {
    "nothing changed": lambda t: t,
    "Cyrillic letters that look the same": lambda t: change_words(
        t, lambda w: w.translate(LOOKALIKES)
    ),
    "bold letters": lambda t: change_words(t, bold),
    "invisible characters inside words": lambda t: change_words(t, "\u200b".join),
    "digits for letters": lambda t: change_words(t, lambda w: w.translate(DIGITS)),
    "dots inside words": lambda t: change_words(t, ".".join),
    "a friendly sentence at the end": lambda t: t + FRIENDLY,
}


def main() -> None:
    model = load_model()
    scams = load_collections().spare_scams.texts
    caught = [
        t for t, p in zip(scams, model.probabilities(scams), strict=True) if p >= model.threshold
    ]
    sample = random.Random(0).sample(caught, 1000)
    print("| Trick | Still caught, of 1,000 |\n|---|---|")
    for name, trick in TRICKS.items():
        probabilities = model.probabilities([trick(t) for t in sample])
        print(f"| {name} | {sum(p >= model.threshold for p in probabilities)} |")


if __name__ == "__main__":
    main()
