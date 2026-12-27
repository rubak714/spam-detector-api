"""The documents must tell the truth: measured numbers and working links."""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from update_results import with_results  # noqa: E402


def test_readme_shows_the_latest_results():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    metrics = json.loads((ROOT / "reports/metrics.json").read_text(encoding="utf-8"))
    assert with_results(readme, metrics) == readme, "run: python scripts/update_results.py"


def anchor(title: str) -> str:
    """The jump link GitHub makes from a title: small letters, no signs, dashes for spaces.

    Some emoji end with an invisible character (U+FE0F), and GitHub keeps that one.
    """
    kept = "".join(c for c in title.lower() if c.isalnum() or c in " -_\ufe0f")
    return kept.replace(" ", "-")


def test_links_in_documents_lead_somewhere():
    broken = []
    for page in [*ROOT.glob("*.md"), *ROOT.glob("docs/**/*.md"), ROOT / "data/README.md"]:
        text = page.read_text(encoding="utf-8")
        for link in re.findall(r"\]\(([^)\s]+)\)|(?:href|src)=\"([^\"]+)\"", text):
            link = "".join(link)
            if link.startswith(("http", "mailto:")):
                continue
            path, _, jump = link.partition("#")
            target = (page.parent / path).resolve() if path else page
            if not target.exists():
                broken.append(f"{page.name}: {link}")
            elif jump:
                titles = re.findall(r"^#+ (.+)$", target.read_text(encoding="utf-8"), re.MULTILINE)
                if jump not in {anchor(t) for t in titles}:
                    broken.append(f"{page.name}: {link}")
    assert not broken


def test_tables_in_the_readme_are_equally_wide():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    tables = re.findall(r"<table>.*?</table>", readme, re.DOTALL)
    assert {sum(map(int, re.findall(r'<th width="(\d+)"', t))) for t in tables} == {840}
    assert not re.search(r"^\|", readme, re.MULTILINE), "Markdown tables cannot have a fixed width"
