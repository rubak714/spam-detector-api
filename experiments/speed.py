"""How long does one answer take?

Run it with: python experiments/speed.py
"""

import statistics
import time

from spam_detector.data import load_collections
from spam_detector.model import MODEL_PATH, load_model


def milliseconds(action, repeat: int) -> list[float]:
    times = []
    for _ in range(repeat):
        start = time.perf_counter()
        action()
        times.append((time.perf_counter() - start) * 1000)
    return times


def main() -> None:
    texts = load_collections().spare_scams.texts[:1000]
    print("| Action | Typical time |\n|---|---|")
    print(f"| load the model | {statistics.median(milliseconds(load_model, 5)):.0f} ms |")
    model = load_model()
    singles = [
        milliseconds(lambda t=t: (model.probabilities([t]), model.explain(t)), 1)[0] for t in texts
    ]
    print(f"| judge and explain one message | {statistics.median(singles):.1f} ms |")
    batch = milliseconds(lambda: model.probabilities(texts[:100]), 20)
    print(f"| judge 100 messages together | {statistics.median(batch):.0f} ms |")
    print(f"\nThe saved model takes {MODEL_PATH.stat().st_size / 1e6:.1f} MB.")


if __name__ == "__main__":
    main()
