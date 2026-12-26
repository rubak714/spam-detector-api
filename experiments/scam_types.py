"""Which kinds of scams get through?

Uses real scam reports that were used neither for training nor for testing.
Run it with: python experiments/scam_types.py
"""

from charts import bars

from spam_detector.data import fill_placeholders, load_collections, read_modern
from spam_detector.model import load_model

NAMES = {
    "banking": "Bank",
    "delivery": "Parcel",
    "government": "Government",
    "telecom": "Phone company",
    "others": "Other scams",
    "spam": "Advertising",
    "wrong number": "Wrong number",
    "hey mum/dad": "Hey mum, hey dad",
}


def main() -> None:
    model = load_model()
    kind = {fill_placeholders(r["text"]): r["scam_type"] for r in read_modern("scam_reports.csv")}
    texts = load_collections().spare_scams.texts
    judged = list(zip(texts, model.probabilities(texts), strict=True))
    rows = []
    for key, name in NAMES.items():
        caught = [p >= model.threshold for t, p in judged if kind[t] == key]
        rows.append((name, sum(caught) / len(caught), sum(caught), len(caught)))
    rows.sort(key=lambda r: -r[1])
    print("| Kind of scam | Caught | Reports |\n|---|---|---|")
    for name, share, _, count in rows:
        print(f"| {name} | {share:.1%} | {count:,} |")
    bars(
        "scam-types.svg",
        "Scams that sound like a person are the hardest",
        [(name, share, f"{share:.0%}") for name, share, _, _ in rows],
    )


if __name__ == "__main__":
    main()
