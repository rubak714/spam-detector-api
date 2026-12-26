"""How much spam gets through when false alarms must be rarer?

Uses cross-validation on the training messages. Run it with: python experiments/false_alarm_price.py
"""

import numpy as np
from charts import BLUE, ORANGE, lines

from spam_detector.data import load_collections
from spam_detector.model import load_model
from spam_detector.train import judge_unseen, merge

LIMITS = [0.001, 0.002, 0.005, 0.01, 0.02, 0.05]


def main() -> None:
    texts, labels, source = merge(list(load_collections().train.values()))
    probabilities = judge_unseen(load_model().pipeline, texts, labels)
    personal = np.sort(probabilities[(source == 0) & (labels == 0)])
    caught = {"spam from 2011": [], "modern scams": []}
    print("| False alarms allowed | Threshold | Spam from 2011 caught | Modern scams caught |")
    print("|---|---|---|---|")
    for limit in LIMITS:
        threshold = np.nextafter(personal[-1 - int(len(personal) * limit)], 1)
        old = float((probabilities[(source == 0) & (labels == 1)] >= threshold).mean())
        new = float((probabilities[source == 1] >= threshold).mean())
        caught["spam from 2011"].append(old)
        caught["modern scams"].append(new)
        print(f"| {limit * 1000:.0f} in 1,000 | {threshold:.3f} | {old:.1%} | {new:.1%} |")
    lines(
        "false-alarm-price.svg",
        "Fewer false alarms cost caught spam",
        [f"{limit * 1000:.0f}" for limit in LIMITS],
        [
            ("modern scams", BLUE, caught["modern scams"]),
            ("spam from 2011", ORANGE, caught["spam from 2011"]),
        ],
        "personal messages wrongly flagged, of 1,000",
        low=0.6,
    )


if __name__ == "__main__":
    main()
