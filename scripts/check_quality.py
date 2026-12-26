"""Stop a worse model before it is published.

Train first, then run: python scripts/check_quality.py
The limits sit a little below the measured results, so small differences between computers pass.
"""

import json
import sys
from pathlib import Path

REPORT = Path(__file__).resolve().parent.parent / "reports/metrics.json"
MIN_CAUGHT = {"scam_reports": 0.89, "gateway_phishing": 0.87, "messages_2011": 0.85}
MAX_FLAGGED = {
    "messages_2011": 0.015,
    "friendly_links": 0.05,
    "generated_notices": 0.005,
    "hard_cases": 0.15,
}


def problems(test: dict) -> list[str]:
    found = []
    for name, limit in MIN_CAUGHT.items():
        share = test[name]["spam_caught"] / test[name]["spam"]
        if share < limit:
            found.append(f"{name}: only {share:.1%} of the spam is caught, expected {limit:.1%}")
    for name, limit in MAX_FLAGGED.items():
        share = test[name]["false_alarms"] / test[name]["normal"]
        if share > limit:
            found.append(f"{name}: {share:.1%} normal messages flagged, allowed {limit:.1%}")
    return found


def main() -> None:
    found = problems(json.loads(REPORT.read_text(encoding="utf-8"))["test"])
    if found:
        sys.exit("\n".join(found))
    print("The model is good enough to publish.")


if __name__ == "__main__":
    main()
