"""How often does the link check help, and how often does it cry wolf?

The rules were written while looking at every second generated notice. These numbers come from the
other half, from the real personal messages of 2011, and from real phishing texts.

Run it with: python experiments/link_check.py
"""

from spam_detector.data import load_2011, load_gateway_phishing, load_hard_cases, read_modern
from spam_detector.links import ADDRESS, link_warnings
from spam_detector.model import load_model


def generated(label: str) -> list[str]:
    rows = [r for r in read_modern("notices.csv") if r["language"] == "en" and r["label"] == label]
    return [r["text"] for r in rows][1::2]


def main() -> None:
    old, hard = load_2011(), load_hard_cases()
    groups = {
        "Generated imitations of notices": generated("phishing"),
        "Real phishing from SMS gateways": load_gateway_phishing().texts,
        "Hard scams, invented": [t for t, y in zip(*vars(hard).values(), strict=True) if y],
        "Generated genuine notices": generated("ham"),
        "Hard genuine notices, invented": [
            t for t, y in zip(*vars(hard).values(), strict=True) if not y
        ],
        "Real personal messages from 2011": [
            t for t, y in zip(*vars(old).values(), strict=True) if not y
        ],
    }
    model = load_model()
    print("| Messages | With an address | With a warning | Of these, missed by the model |")
    print("|---|---|---|---|")
    for name, texts in groups.items():
        with_address = [t for t in texts if ADDRESS.search(t)]
        warned = [t for t in with_address if link_warnings(t)]
        missed = sum(p < model.threshold for p in model.probabilities(warned)) if warned else 0
        print(f"| {name} | {len(with_address):,} | {len(warned):,} | {missed:,} |")


if __name__ == "__main__":
    main()
