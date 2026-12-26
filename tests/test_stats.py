from concurrent.futures import ThreadPoolExecutor

from spam_detector.stats import Stats


def test_counts_verdicts_and_groups_probabilities():
    stats = Stats()
    stats.record([0.0, 0.05, 0.95, 1.0], threshold=0.9)
    snapshot = stats.snapshot()
    assert (snapshot["checked"], snapshot["spam"], snapshot["normal"]) == (4, 2, 2)
    assert snapshot["histogram"] == [2, 0, 0, 0, 0, 0, 0, 0, 0, 2]


def test_parallel_requests_are_all_counted():
    stats = Stats()
    with ThreadPoolExecutor(8) as pool:
        list(pool.map(lambda _: stats.record([0.5] * 100, 0.9), range(200)))
    assert stats.snapshot()["checked"] == 20_000
