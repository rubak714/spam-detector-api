"""Is a friend who sends a link mistaken for a scammer?

Only 7 of the 3,601 normal messages from 2011 contain a link, so the model may learn that a link
means spam. This puts a link into a share of the normal training messages and looks at both sides:
normal messages with a link that are flagged, and scams that are caught. All messages counted here
were kept out of training, and none of them belongs to the final test.

Run it with: python experiments/friendly_links.py
"""

import numpy as np

from spam_detector.data import Dataset, load_collections, split, with_links
from spam_detector.train import fit

SHARES = [0, 0.05, 0.1, 0.2]


def flagged(model, texts: list[str]) -> float:
    return float((np.array(model.probabilities(texts)) >= model.threshold).mean())


def main() -> None:
    collections = load_collections()
    _, scams, notices = collections.train.values()
    learn, held_out = split(collections.only_2011)
    texts = [t for t, y in zip(held_out.texts, held_out.labels, strict=True) if not y]
    normal = Dataset(texts, [0] * len(texts))
    print("| Training messages with a link | Flagged | Flagged with a link | New scams caught |")
    print("|---|---|---|---|")
    for share in SHARES:
        model = fit([with_links(learn, share), scams, notices])
        plain, linked = flagged(model, normal.texts), flagged(model, with_links(normal, 1).texts)
        caught = flagged(model, collections.spare_scams.texts)
        print(f"| {share:.0%} | {plain:.1%} | {linked:.1%} | {caught:.1%} |", flush=True)


if __name__ == "__main__":
    main()
