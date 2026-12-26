"""How many newer messages does the model need?

Trains on the 2011 messages plus a growing number of newer ones, half scams and half notices, and
counts the caught scams among reports that were never used for training or testing.
Run it with: python experiments/learning_curve.py
"""

import numpy as np
from charts import BLUE, lines

from spam_detector.data import Dataset, load_collections
from spam_detector.train import fit

AMOUNTS = [0, 200, 1000, 3000, 6000, 12000]


def main() -> None:
    collections = load_collections()
    old, scams, notices = collections.train.values()
    shares = []
    print("| Newer messages in training | New scams caught |\n|---|---|")
    for amount in AMOUNTS:
        half = amount // 2
        parts = [old]
        if half:
            parts += [Dataset(d.texts[:half], d.labels[:half]) for d in (scams, notices)]
        model = fit(parts)
        probabilities = np.array(model.probabilities(collections.spare_scams.texts))
        shares.append(float((probabilities >= model.threshold).mean()))
        print(f"| {amount:,} | {shares[-1]:.1%} |", flush=True)
    lines(
        "learning-curve.svg",
        "About 3,000 newer messages are enough",
        [f"{amount:,}" for amount in AMOUNTS],
        [("scams caught", BLUE, shares)],
        "newer messages added to the training data",
    )


if __name__ == "__main__":
    main()
