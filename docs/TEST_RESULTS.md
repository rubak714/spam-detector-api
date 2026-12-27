# Test results

Run by Claude on 27 December 2026, on Linux in a cloud computer. GitHub repeats the automatic parts on every
push to `main`.

## Automatic tests

`pytest`: 196 passed, 0 failed. GitHub runs them on Linux and on Windows. They need no download, because they
train on a small invented collection.

| ID | What is checked | Expected | Status |
|---|---|---|---|
| U1 | word scores plus `baseline` | exactly the log-odds of the model | pass, failed in the first version |
| U2 | a word marked in the answer | stands at that place in the original message, also after undisguising | pass |
| U3 | 40 requests from eight senders at once | everybody gets their own answer | pass |
| U4 | half a character, or a number that is not a number | refused with 422 | pass, crashed with 500 before |
| U5 | an error answer | never contains the message | pass, failed before |
| U6 | a message that contains HTML | shown as text, not run by the page | pass |
| U7 | random text of all kinds | the tokenizer never crashes | pass |
| U8 | near-copies | never on both sides of the split | pass |
| U9 | a busy download server | four attempts, then a clear error | pass, one attempt before |
| U10 | results table in the README | equal to the last training run | pass |
| U12 | genuine and imitated addresses | only the imitated ones get a warning | pass |
| U11 | links and jump links in all documents | lead somewhere | pass |

## The model

`python scripts/check_quality.py` stops a model that is worse than these floors:

| Collection | Caught, at least | Flagged, at most |
|---|---|---|
| Scams people reported | 89% | |
| Phishing from gateways | 87% | |
| Messages from 2011 | 85% | 1.5% |
| The same personal messages with a link | | 5% |
| Generated notices | | 0.5% |
| Hard notices | | 15% |

The floor for the gateways was 93% until 26 December. I lowered it together with
[decision 0005](adr/0005-links-in-normal-messages.md), which has a price, and not to hide a failure.

## The container

`python scripts/check_container.py` looks at the running container from outside.

| ID | Expected | Status |
|---|---|---|
| C1 | a scam is called spam, a login code is let through | pass |
| C2 | an empty message is refused with 422, a huge one with 413 | pass |
| C3 | the server does not run as root | pass |
| C4 | nobody can change files inside | pass |
| C5 | messages do not appear in the logs | pass |

`pip-audit`: no known security problems in the packages on this date.

## Not tested

| What | Why |
|---|---|
| Docker Desktop on Windows or macOS | no such computer was available. GitHub runs only the Python tests on Windows |
| Many users for a long time | outside the goal |
| Real messages of today | there is no open collection, see [limits](LIMITATIONS.md) |
| Other languages | the model only learned English |
| Screen readers | the pages use normal headings, labels and buttons, but nobody has listened to them |
