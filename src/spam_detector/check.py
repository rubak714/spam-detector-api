"""Check one message in the terminal: python -m spam_detector.check "Your parcel is waiting" """

import argparse

from .links import link_warnings
from .model import load_model


def describe(model, text: str) -> str:
    probability = model.probabilities([text])[0]
    verdict = "SPAM" if probability >= model.threshold else "not spam"
    lines = [f"{verdict}  ({probability:.1%}, called spam from {model.threshold:.1%})", ""]
    for word in model.explain(text).words:
        side = "+" if word.score > 0 else "-"
        lines.append(
            f"{word.score:+6.2f}  {word.text[:30]:30}  {side * round(abs(word.score) * 4)}"
        )
    lines += [f"\nLook twice: {w['address']} ({w['reason']})" for w in link_warnings(text)]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Is this text message spam?")
    parser.add_argument("text")
    print(describe(load_model(), parser.parse_args().text))


if __name__ == "__main__":
    main()
