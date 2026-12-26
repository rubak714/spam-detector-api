"""When the model says 90%, is it spam in 90% of the cases?

Uses cross-validation on the training messages. Run it with: python experiments/calibration.py
"""

import numpy as np

from spam_detector.data import load_collections
from spam_detector.model import load_model
from spam_detector.train import judge_unseen, merge

EDGES = [0, 0.05, 0.25, 0.5, 0.75, 0.95, 1.0001]


def main() -> None:
    texts, labels, _ = merge(list(load_collections().train.values()))
    probabilities = judge_unseen(load_model().pipeline, texts, labels)
    print("| The model says | On average | Really spam | Messages |\n|---|---|---|---|")
    for low, high in zip(EDGES, EDGES[1:], strict=False):
        chosen = (probabilities >= low) & (probabilities < high)
        print(
            f"| {low:.0%} to {min(high, 1):.0%} | {probabilities[chosen].mean():.0%} "
            f"| {np.mean(labels[chosen]):.0%} | {chosen.sum():,} |"
        )


if __name__ == "__main__":
    main()
