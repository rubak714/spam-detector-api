"""Load the message collections and split them without leaking near-copies.

Many messages repeat, and some spam differs only in its phone number. A copy that lands in both
train and test inflates the score, so near-identical messages are reduced to one before splitting.
"""

import csv
import hashlib
import random
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from sklearn.model_selection import train_test_split

from .text import analyze_tokens

SEED = 42
LABELS = {"ham": 0, "spam": 1}
LINK_SHARE = 0.1  # chosen in experiments/friendly_links.py

# Messages published in 2011, committed to this repository.
SMS_2011 = Path("data/SMSSpamCollection")

# Newer collections, downloaded by ``python -m spam_detector.data``. See data/README.md.
MODERN = Path("data/modern")
GITHUB = "https://raw.githubusercontent.com"
IMC25 = f"{GITHUB}/reportsmishing/Smishing-Dataset-IMC25/a6175560b57387199871e51fbef6bc523d2516b4"
NCSU = f"{GITHUB}/wspr-ncsu/sms-phishing/a4f18cedc9909cbf8234eea3c2028080a1e95cd4"
OTS = f"{GITHUB}/TelecomsXChangeAPi/OpenTextShield/5d842166e2cf7a4dedad9956dc09b96fb5b4d305"
OTS_CURATED = f"{OTS}/src/mBERT/training/model-training/dataset/curated"
DOWNLOADS = {
    "scam_reports.csv": (
        f"{IMC25}/dataset/final_dataset_output.csv",
        "1bbd1e9e82c3ea023112207b80da268a5c4a07d2353c2b0898360ab037fa9a64",
    ),
    "notices.csv": (
        f"{OTS_CURATED}/synthetic_legit_notices_v1.csv",
        "b7b0e15986fda28fb79606af220c7661f48931999cb9bd8a3f5a9a7a3f3ebe28",
    ),
    "hard_notices.csv": (
        f"{OTS}/evals/datasets/hard_legit_a2p_v1.csv",
        "68831c24048ecc4f0eaf9349019349ca3d1baefd5abdf7d628cebefcb0510ec9",
    ),
    "hard_mixed.csv": (
        f"{OTS}/evals/datasets/fable5_adversarial_v1_clean.csv",
        "308172406a326b67f6da89259ba91f847e335a172d23349c20bc35d13c2fb7cd",
    ),
    "gateway_phishing.csv": (
        f"{NCSU}/phishing_messages.csv",
        "d125c394af792faeb2b71b3f7100cad3b4cece02aff78cb4ec1fb9e7db90f230",
    ),
}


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


def load_2011() -> Dataset:
    return parse(SMS_2011.read_text(encoding="utf-8"))


def read_modern(name: str) -> list[dict[str, str]]:
    with (MODERN / name).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def fill_placeholders(text: str) -> str:
    """The scam reports hide details behind tags such as ``<URL>`` or ``<DATE_TIME>``.

    Only scams have these tags, so a model would learn the tag instead of the scam. Links and
    phone numbers become ordinary ones, the other tags are removed.
    """
    text = text.replace("<URL>", " http://link.example ").replace("<PHONE_NUMBER>", " 07000000000 ")
    return " ".join(re.sub(r"<[A-Z_]+>", " ", text).split())


def is_bare_code(text: str) -> bool:
    """People also report genuine login codes. Without a link or number there is no scam in them."""
    names_code = re.search(r"\b(code|otp|passcode)\b", text, re.IGNORECASE)
    return bool(names_code) and not {"<url>", "<phone>"}.intersection(analyze_tokens(text))


def load_scam_reports() -> Dataset:
    """Real scam messages that people reported online, 2017 to 2024."""
    rows = read_modern("scam_reports.csv")
    texts = [fill_placeholders(r["text"]) for r in rows if r["language"] == "English"]
    # Shorter ones are fragments, such as a lone name.
    texts = [t for t in texts if len(t) >= 20 and not is_bare_code(t)]
    return Dataset(texts, [1] * len(texts))


def load_notices() -> Dataset:
    """Generated legitimate notices: codes, deliveries, bank alerts, bills."""
    rows = read_modern("notices.csv")
    texts = [r["text"] for r in rows if r["language"] == "en" and r["label"] == "ham"]
    return Dataset(texts, [0] * len(texts))


def load_hard_cases() -> Dataset:
    """Invented modern messages meant to be hard: scams, and normal ones that look like scams."""
    rows = read_modern("hard_notices.csv") + read_modern("hard_mixed.csv")
    rows = [r for r in rows if r["language"] == "en"]
    return Dataset([r["text"] for r in rows], [int(r["label"] != "ham") for r in rows])


def load_gateway_phishing() -> Dataset:
    """Real phishing texts caught by public SMS gateways, one per opening.

    A few campaigns sent thousands of variations, so only the first message with the same first
    three words is kept. English is recognised by its commonest words.
    """
    english = {"your", "you", "the", "to", "is", "has", "for", "and", "please", "now", "with"}
    first: dict[tuple[str, ...], str] = {}
    for row in read_modern("gateway_phishing.csv"):
        words = fingerprint(row["message"]).split()
        if len(english.intersection(words)) >= 2:
            first.setdefault(tuple(words[:3]), " ".join(row["message"].split()))
    return Dataset(list(first.values()), [1] * len(first))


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


def split(data: Dataset) -> tuple[Dataset, Dataset]:
    """Stratified split: the spam share is the same on both sides."""
    x_train, x_test, y_train, y_test = train_test_split(
        data.texts, data.labels, test_size=0.2, stratify=data.labels, random_state=SEED
    )
    return Dataset(x_train, y_train), Dataset(x_test, y_test)


def without_copies(data: Dataset, others: list[Dataset]) -> Dataset:
    """Drop messages that are near-identical to one in ``others``."""
    seen = {fingerprint(text) for other in others for text in other.texts}
    kept = [
        (t, y) for t, y in zip(data.texts, data.labels, strict=True) if fingerprint(t) not in seen
    ]
    return Dataset([t for t, _ in kept], [y for _, y in kept])


def with_links(data: Dataset, share: float) -> Dataset:
    """Put a link in front of or behind a share of the normal messages."""
    rng = random.Random(SEED)
    texts = []
    for text, label in zip(data.texts, data.labels, strict=True):
        if label == LABELS["ham"] and rng.random() < share:
            text = rng.choice([f"{text} http://link.example", f"http://link.example {text}"])
        texts.append(text)
    return Dataset(texts, data.labels)


@dataclass(frozen=True)
class Collections:
    train: dict[str, Dataset]
    tests: dict[str, Dataset]
    only_2011: Dataset  # the old training messages as they were published
    # Real scam reports used neither for training nor for the final test. Experiments use these.
    spare_scams: Dataset


def load_collections() -> Collections:
    old_train, old_test = split(deduplicate(load_2011()))
    scams, scam_test = split(deduplicate(load_scam_reports()))
    notice_train, notice_test = split(deduplicate(load_notices()))
    tests = {
        "messages_2011": old_test,
        "scam_reports": scam_test,
        "generated_notices": notice_test,
        "hard_cases": load_hard_cases(),
        "gateway_phishing": load_gateway_phishing(),
    }
    personal = [t for t, y in zip(old_test.texts, old_test.labels, strict=True) if not y]
    tests["friendly_links"] = with_links(Dataset(personal, [0] * len(personal)), share=1)
    # As many scams as notices, so that neither kind of modern message dominates.
    n = len(notice_train)
    train = {
        "messages_2011": old_train,
        "scam_reports": Dataset(scams.texts[:n], scams.labels[:n]),
        "generated_notices": notice_train,
    }
    train = {name: without_copies(d, list(tests.values())) for name, d in train.items()}
    only_2011 = train["messages_2011"]
    # Almost no message from 2011 has a link, so without this step a link alone looks like a scam.
    train["messages_2011"] = with_links(only_2011, LINK_SHARE)
    return Collections(train, tests, only_2011, Dataset(scams.texts[n:], scams.labels[n:]))


def fetch(url: str, attempts: int = 4) -> bytes:
    """Download servers are sometimes busy for a moment, so ask again before giving up."""
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(url, timeout=60) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            if error.code < 500 or attempt == attempts:
                raise
            time.sleep(2**attempt)


def download() -> None:
    MODERN.mkdir(exist_ok=True)
    for name, (url, sha256) in DOWNLOADS.items():
        content = fetch(url)
        if hashlib.sha256(content).hexdigest() != sha256:
            raise RuntimeError(f"{url} is not the expected file")
        (MODERN / name).write_bytes(content)
        print(f"Saved {MODERN / name}")


if __name__ == "__main__":
    download()
