"""Write the measured numbers into the README, so that nobody types them by hand.

Run it after training: python scripts/update_results.py
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
START, END = "<!-- results:start -->", "<!-- results:end -->"

ROWS = [
    ("Real modern scams that people reported", "scam_reports", "spam_caught", "spam"),
    ("Real phishing from public SMS gateways", "gateway_phishing", "spam_caught", "spam"),
    ("Hard modern scams, invented", "hard_cases", "spam_caught", "spam"),
    ("Real spam from 2011", "messages_2011", "spam_caught", "spam"),
    ("Bank, delivery and code notices, generated", "generated_notices", "false_alarms", "normal"),
    ("Hard notices that look like scams, invented", "hard_cases", "false_alarms", "normal"),
    ("Real personal messages from 2011", "messages_2011", "false_alarms", "normal"),
    ("The same personal messages with a link", "friendly_links", "false_alarms", "normal"),
]


def table(metrics: dict) -> str:
    before, after = metrics["test_when_trained_on_2011_only"], metrics["test"]
    columns = ["Messages the model has never seen", "How many", "2011 data only"]
    columns += ["With newer data", "Likely range"]
    lines = ["| " + " | ".join(columns) + " |", "|---" * len(columns) + "|"]
    section = None
    for name, collection, count, total in ROWS:
        if count != section:
            section = count
            title = "🎣 Spam caught" if count == "spam_caught" else "🔕 Normal messages flagged"
            lines.append(f"| **{title}** | | | | |")
        size = after[collection][total]
        cells = [
            f"{r[collection][count]:,} ({r[collection][count] / size:.1%})" for r in (before, after)
        ]
        key = "recall_range" if count == "spam_caught" else "false_alarm_range"
        low, high = after[collection][key]
        cells.append(f"{low:.1%} to {high:.1%}")
        lines.append(f"| {name} | {size:,} | {cells[0]} | **{cells[1]}** | {cells[2]} |")
    return "\n".join(lines)


def with_results(readme: str, metrics: dict) -> str:
    block = f"{START}\n{table(metrics)}\n{END}"
    return re.sub(f"{START}.*{END}", lambda _: block, readme, flags=re.DOTALL)


def main() -> None:
    metrics = json.loads((ROOT / "reports/metrics.json").read_text(encoding="utf-8"))
    text = with_results(README.read_text(encoding="utf-8"), metrics)
    README.write_text(text, encoding="utf-8", newline="\n")
    print(table(metrics))


if __name__ == "__main__":
    main()
