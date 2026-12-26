import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from check_quality import problems  # noqa: E402

TEST = json.loads((ROOT / "reports/metrics.json").read_text(encoding="utf-8"))["test"]


def test_the_published_model_passes():
    assert problems(TEST) == []


def test_a_model_that_never_says_spam_is_stopped():
    lazy = copy.deepcopy(TEST)
    for result in lazy.values():
        result["spam_caught"] = 0
    assert len(problems(lazy)) == 3


def test_a_model_that_always_says_spam_is_stopped():
    nervous = copy.deepcopy(TEST)
    for result in nervous.values():
        result["false_alarms"] = result["normal"]
    assert len(problems(nervous)) == 4
