import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from quiz import pick, play  # noqa: E402

CASES = [(f"scam {i}", 1) for i in range(9)] + [(f"normal {i}", 0) for i in range(9)]


def test_same_round_gives_the_same_messages():
    assert pick(CASES, 3) == pick(CASES, 3)
    assert sum(label for _, label in pick(CASES, 3)) == 5


def test_counts_right_answers_and_asks_again_after_a_typo(model):
    answers = iter(["maybe", "y", "N"])
    cases = [("Claim your free cash prize, call 09061701461", 1), ("See you at the cafe", 0)]
    you, _ = play(model, cases, ask=lambda _: next(answers), say=lambda *a, **k: None)
    assert you == 2
