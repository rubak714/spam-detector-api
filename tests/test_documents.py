"""The documents must tell the truth: measured numbers and working links."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from update_results import with_results  # noqa: E402


def test_readme_shows_the_latest_results():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    metrics = json.loads((ROOT / "reports/metrics.json").read_text(encoding="utf-8"))
    assert with_results(readme, metrics) == readme, "run: python scripts/update_results.py"
