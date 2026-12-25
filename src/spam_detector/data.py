"""Load the SMS Spam Collection and split it without leaking near-copies.

The raw file repeats many messages, and some spam differs only in its phone number. A copy that
lands in both train and test inflates the score, so near-identical messages are reduced to one
before splitting.
"""

import argparse
import hashlib
import io
import re
import urllib.request
import zipfile
from dataclasses import dataclass
from pathlib import Path

from sklearn.model_selection import train_test_split

DATA_URL = "https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip"
DATA_MEMBER = "SMSSpamCollection"
DATA_PATH = Path("data/SMSSpamCollection")
LABELS = {"ham": 0, "spam": 1}
SEED = 42


@dataclass(frozen=True)
class Dataset:
    texts: list[str]
    labels: list[int]

    def __len__(self) -> int:
        return len(self.texts)

    @property
    def spam_share(self) -> float:
        return sum(self.labels) / len(self.labels)


def parse(raw: str) -> Dataset:
    """Parse ``label<TAB>message`` lines. Quotes are ordinary characters in this file."""
    texts, labels = [], []
    for number, line in enumerate(raw.split("\n"), start=1):
        if not line.strip():
            continue
        label, tab, text = line.rstrip("\r").partition("\t")
        if not tab or label not in LABELS:
            raise ValueError(f"line {number}: expected 'ham' or 'spam', a tab and a message")
        labels.append(LABELS[label])
        texts.append(text)
    return Dataset(texts, labels)


def load(path: Path = DATA_PATH) -> Dataset:
    if not path.exists():
        raise FileNotFoundError(f"{path} is missing. Run: python -m spam_detector.data")
    return parse(path.read_text(encoding="utf-8"))


def fingerprint(text: str) -> str:
    """Messages with the same fingerprint differ only in case, punctuation or digits."""
    text = re.sub(r"\d+", "0", text.lower())
    return re.sub(r"[\W_]+", " ", text).strip()


def deduplicate(data: Dataset) -> Dataset:
    """Keep the first of each group of near-identical messages; drop groups with mixed labels."""
    groups: dict[str, list[int]] = {}
    for i, text in enumerate(data.texts):
        # Messages with no letters or digits, such as ":-)", are told apart by their raw text.
        groups.setdefault(fingerprint(text) or text, []).append(i)
    keep = [g[0] for g in groups.values() if len({data.labels[i] for i in g}) == 1]
    return Dataset([data.texts[i] for i in keep], [data.labels[i] for i in keep])


def split(data: Dataset, test_size: float = 0.2) -> tuple[Dataset, Dataset]:
    """Stratified split: the spam share is the same on both sides."""
    x_train, x_test, y_train, y_test = train_test_split(
        data.texts, data.labels, test_size=test_size, stratify=data.labels, random_state=SEED
    )
    return Dataset(x_train, y_train), Dataset(x_test, y_test)


def download(path: Path = DATA_PATH) -> None:
    with urllib.request.urlopen(DATA_URL, timeout=60) as response:
        archive = zipfile.ZipFile(io.BytesIO(response.read()))
    content = archive.read(DATA_MEMBER)
    parse(content.decode("utf-8"))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    print(f"Saved {path} (sha256 {hashlib.sha256(content).hexdigest()})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Download the SMS Spam Collection from UCI.")
    parser.add_argument("--out", type=Path, default=DATA_PATH)
    download(parser.parse_args().out)
