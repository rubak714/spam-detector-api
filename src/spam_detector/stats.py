"""Count verdicts since the server started. Only numbers are kept, never a message."""

from collections.abc import Iterable
from datetime import UTC, datetime
from threading import Lock


class Stats:
    def __init__(self) -> None:
        self.started = datetime.now(UTC)
        self.spam = 0
        self.normal = 0
        # How many answers fell into 0-10%, 10-20% and so on.
        self.histogram = [0] * 10
        self._lock = Lock()  # requests are answered in parallel

    def record(self, probabilities: Iterable[float], threshold: float) -> None:
        with self._lock:
            for p in probabilities:
                self.histogram[min(int(p * 10), 9)] += 1
                if p >= threshold:
                    self.spam += 1
                else:
                    self.normal += 1

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "since": self.started.isoformat(timespec="seconds"),
                "checked": self.spam + self.normal,
                "spam": self.spam,
                "normal": self.normal,
                "histogram": list(self.histogram),
            }
