"""Write the measured numbers into the README and its chart. Nobody types them by hand.

Run it after training: python scripts/update_results.py
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "experiments"))

from charts import BLUE, ORANGE, SOFT, save, text  # noqa: E402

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
    """HTML, because GitHub ignores column widths in Markdown tables."""
    before, after = metrics["test_when_trained_on_2011_only"], metrics["test"]
    columns = [("Messages the model has never seen", 300), ("How many", 90)]
    columns += [("Old data only", 140), ("With newer data", 150), ("Likely range", 160)]
    lines = ["<table>", "<tr>"]
    lines += [f'<th width="{width}" align="left">{title}</th>' for title, width in columns]
    lines.append("</tr>")
    section = None
    for name, collection, count, total in ROWS:
        if count != section:
            section = count
            title = "🎣 Spam caught" if count == "spam_caught" else "🔕 Normal messages flagged"
            lines.append(f'<tr><td colspan="5"><b>{title}</b></td></tr>')
        size = after[collection][total]
        old, new = (
            f"{r[collection][count]:,} ({r[collection][count] / size:.1%})" for r in (before, after)
        )
        key = "recall_range" if count == "spam_caught" else "false_alarm_range"
        low, high = after[collection][key]
        cells = [name, f"{size:,}", old, f"<b>{new}</b>", f"{low:.1%} to {high:.1%}"]
        lines.append("<tr>" + "".join(f"<td>{cell}</td>" for cell in cells) + "</tr>")
    return "\n".join([*lines, "</table>"])


def chart(metrics: dict) -> None:
    """The same numbers as a picture: spam caught on top, normal messages flagged below."""
    before, after = metrics["test_when_trained_on_2011_only"], metrics["test"]
    left, full, y = 330, 330, 92
    parts = [
        f'<rect x="24" y="52" width="12" height="12" rx="3" fill="{ORANGE}"/>',
        text(42, 63, "learned from old messages only", color=SOFT),
        f'<rect x="262" y="52" width="12" height="12" rx="3" fill="{BLUE}"/>',
        text(280, 63, "learned from newer messages too", color=SOFT),
    ]
    section = None
    for name, collection, count, total in ROWS:
        if count != section:
            section = count
            caught = count == "spam_caught"
            title = "Spam caught: long is good" if caught else "Normal flagged: short is good"
            parts.append(text(24, y + 12, title, size=15, bold=True))
            y += 28
        parts.append(text(left - 12, y + 17, name, anchor="end", size=12))
        for result, color in ((before, ORANGE), (after, BLUE)):
            share = result[collection][count] / result[collection][total]
            width = max(share * full, 2) if share else 0
            parts.append(
                f'<rect x="{left}" y="{y}" width="{width:.1f}" height="11" rx="2" fill="{color}"/>'
            )
            parts.append(text(left + width + 8, y + 10, f"{share:.1%}", size=12, bold=True))
            y += 13
        y += 12
    save("results.svg", "Old training against new training", y + 6, parts)


def with_results(readme: str, metrics: dict) -> str:
    block = f"{START}\n{table(metrics)}\n{END}"
    return re.sub(f"{START}.*{END}", lambda _: block, readme, flags=re.DOTALL)


def main() -> None:
    metrics = json.loads((ROOT / "reports/metrics.json").read_text(encoding="utf-8"))
    readme = with_results(README.read_text(encoding="utf-8"), metrics)
    README.write_text(readme, encoding="utf-8", newline="\n")
    chart(metrics)
    print("Updated README.md and docs/diagrams/results.svg")


if __name__ == "__main__":
    main()
