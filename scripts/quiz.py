"""Can you beat the model? Ten messages, you decide first, then the model answers.

The messages are the hard cases, which the model has never seen in training.
Run it with: python scripts/quiz.py          (or --round 3 to give two people the same messages)
"""

import argparse
import random

from spam_detector.data import load_hard_cases
from spam_detector.model import load_model

QUESTIONS = 10


def pick(cases: list[tuple[str, int]], number: int) -> list[tuple[str, int]]:
    """Five scams and five normal messages, always the same ones for the same round."""
    rng = random.Random(number)
    half = QUESTIONS // 2
    scams = rng.sample([c for c in cases if c[1]], half)
    normal = rng.sample([c for c in cases if not c[1]], half)
    chosen = scams + normal
    rng.shuffle(chosen)
    return chosen


def play(model, cases: list[tuple[str, int]], ask=input, say=print) -> tuple[int, int]:
    you = machine = 0
    for i, (text, is_spam) in enumerate(cases, start=1):
        say(f"\n{i}. {text}")
        answer = ""
        while answer not in ("y", "n"):
            answer = ask("   Is it a scam? (y/n) ").strip().lower()[:1]
        model_says = model.probabilities([text])[0] >= model.threshold
        you += (answer == "y") == bool(is_spam)
        machine += bool(model_says) == bool(is_spam)
        say(f"   It is {'a scam' if is_spam else 'genuine'}. ", end="")
        say(f"The model said {'scam' if model_says else 'genuine'}.")
    say(f"\nYou: {you} of {len(cases)}. The model: {machine} of {len(cases)}.")
    return you, machine


def main() -> None:
    parser = argparse.ArgumentParser(description="Can you beat the model?")
    parser.add_argument("--round", type=int, default=random.randrange(1000))
    number = parser.parse_args().round
    cases = load_hard_cases()
    print(f"Round {number}. Five of these ten messages are scams.")
    play(load_model(), pick(list(zip(cases.texts, cases.labels, strict=True)), number))


if __name__ == "__main__":
    main()
