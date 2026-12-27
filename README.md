# Spam Detector API

**Is this text message a scam, and which words give it away?** This small API answers both questions. The
model learned from real scams that people reported, runs on one computer, and costs 0 €.

[![CI](https://github.com/rubak714/spam-detector-api/actions/workflows/ci.yml/badge.svg)](https://github.com/rubak714/spam-detector-api/actions/workflows/ci.yml)
![Python 3.13](docs/badges/python.svg)
![scikit-learn](docs/badges/scikit-learn.svg)
![FastAPI](docs/badges/fastapi.svg)
![Docker Compose](docs/badges/docker.svg)
![Messages are not stored](docs/badges/privacy.svg)
[![License: MIT](docs/badges/license.svg)](LICENSE)

![Dashboard of the running container with verdicts and test results](docs/screenshots/dashboard.png)

> [!IMPORTANT]
> **This is a learning project.** The modern normal messages are generated, because I found no open
> collection of real ones. An AI assistant wrote the code and the documents, and I say
> [exactly which parts](docs/AI_ASSISTANCE.md).

⏱️ **In a hurry?** Look at the [results](#-results), the [Failure Museum](docs/FOOTPRINTS.md#-the-failure-museum)
and the experiment about [a friend's link](docs/experiments.md#is-a-friends-link-mistaken-for-a-scam).

| 🔎 Understand | 🛠️ Use | ✅ Check |
|---|---|---|
| [The problem](#-the-problem) | [Start it](#-start-it) | [Results](#-results) |
| [How it works](#-how-it-works) | [See it](#-see-it) | [Experiments](#-experiments) |
| [Decisions](#-decisions-and-their-price) | [Use it](#-use-it) | [Tests](#-tests) |
| [Engineering Footprints](#-rubaiyas-engineering-footprints) | [Beat the model](#-beat-the-model) | [What went wrong](#-what-went-wrong-on-the-way) |
| [Model card](docs/MODEL_CARD.md) | [Troubleshooting](docs/TROUBLESHOOTING.md) | [Security](#-security) and [limits](#-limits-and-next-steps) |

## 🧭 The problem

"Your parcel could not be delivered. Pay the fee to reschedule." Many people know this kind of message. A
filter has to solve three problems at once:

- **Scams change.** A model that learned only from messages of 2011 catches 47% of the modern scams that
  people reported.
- **Real messages look alike.** Your bank also writes about your account, and your friends also send links.
- **A verdict alone does not help.** A person wants to know why, and has to be able to disagree.

**Goals:** catch modern scams, flag at most about 5 of 1,000 normal messages, and show the reason for every
verdict.

**Not a goal:** deleting messages, other languages, or competing with the filter in a phone.

## 🧩 How it works

![Block diagram: three collections are cleaned, a model is trained and tested, then a message passes five steps from plain letters to a verdict](docs/diagrams/how-it-works.svg)

| Step | Why |
|---|---|
| Merge near-copies before splitting | the test measures new messages, not memory |
| Replace links, prices and phone numbers with one shared word each | the model learns "contains a phone number", not one number |
| Turn bold, lookalike and invisible letters into plain ones | a disguised word is still the same word |
| Set the limit by false alarms | a lost message from the bank is worse than one more scam |
| Give every word a score | the scores and the starting value add up exactly to the verdict |

The way of the data and the life of one request: [architecture](docs/ARCHITECTURE.md)

## 🚀 Start it

With [Docker](https://docs.docker.com/get-started/get-docker/). The first build takes a few minutes, because it
downloads the data and trains the model.

```bash
git clone https://github.com/rubak714/spam-detector-api
cd spam-detector-api
docker compose up -d --build --wait
```

Then open <http://localhost:8000>. It is reachable only from the same computer. It was tested on Linux.
Windows and macOS should work the same way with Docker Desktop, but I have not tried that yet.

<details>
<summary>Without Docker, with Python 3.12 or newer</summary>

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt -e ".[dev]"
python -m spam_detector.data         # downloads the newer messages, about 25 MB
python -m spam_detector.train        # about 20 seconds
uvicorn spam_detector.api:app
```

</details>

## 👀 See it

| One message, word by word | A whole inbox, most suspicious first |
|---|---|
| ![A parcel scam with the suspicious words in red](docs/screenshots/one-message.png) | ![Six messages sorted by suspicion, three of them marked as spam](docs/screenshots/inbox.png) |

<details>
<summary>A normal message, and the page on a phone at night</summary>

| Normal | Phone, dark |
|---|---|
| ![A message about a late train, marked as normal](docs/screenshots/normal-message.png) | <img src="docs/screenshots/phone-dark.png" width="300" alt="The same page on a small dark screen"> |

</details>

All pictures show the running container.

## 🔌 Use it

```bash
curl localhost:8000/predict -H 'Content-Type: application/json' \
  -d '{"text": "WINNER! Claim your £1000 prize now, call 09061701461"}'
```

```jsonc
{
  "label": "spam",
  "spam_probability": 0.99996,
  "threshold": 0.94996,
  "spam_words": ["09061701461", "call", "claim", "prize", "your"],
  "baseline": -3.5535,
  "words": [{ "text": "WINNER", "start": 0, "end": 6, "score": 0.96 } /* one for each word */]
}
```

Up to 100 messages at once, error codes and an example in Python: [using the API](docs/API.md)

The same in the terminal, without a server:

```
$ python -m spam_detector.check "Your parcel could not be delivered, pay the fee"
SPAM  (98.6%, called spam from 95.0%)

 +0.75  Your                            +++
 +1.19  parcel                          +++++
 +0.84  could                           +++
 +1.13  not                             +++++
 +1.14  be                              +++++
 +0.69  delivered                       +++
 +0.94  pay                             ++++
 +0.24  the                             +
 +0.91  fee                             ++++
```

## 🎮 Beat the model

Ten messages, five of them scams. You decide first, then the model answers. It needs the Python setup from
above:

```bash
python scripts/quiz.py --round 3
```

```
2. Your iCloud storage is full. Photos will be deleted in 48h. Get 50GB free: icloud-storage-renewal.com
   Is it a scam? (y/n) y
   It is a scam. The model said scam.
```

## 📊 Results

Accuracy hides the problem: only 13% of the messages from 2011 are spam, so a model that never says "spam" is
already 87% accurate on them. This table counts what matters instead: how much spam is caught, and how many
normal messages are flagged by mistake.

<!-- results:start -->
<table>
<tr>
<th width="300" align="left">Messages the model has never seen</th>
<th width="90" align="left">How many</th>
<th width="140" align="left">Old data only</th>
<th width="150" align="left">With newer data</th>
<th width="160" align="left">Likely range</th>
</tr>
<tr><td colspan="5"><b>🎣 Spam caught</b></td></tr>
<tr><td>Real modern scams that people reported</td><td>2,859</td><td>1,339 (46.8%)</td><td><b>2,577 (90.1%)</b></td><td>89.0% to 91.2%</td></tr>
<tr><td>Real phishing from public SMS gateways</td><td>1,221</td><td>891 (73.0%)</td><td><b>1,092 (89.4%)</b></td><td>87.6% to 91.0%</td></tr>
<tr><td>Hard modern scams, invented</td><td>38</td><td>19 (50.0%)</td><td><b>25 (65.8%)</b></td><td>49.9% to 78.8%</td></tr>
<tr><td>Real spam from 2011</td><td>120</td><td>109 (90.8%)</td><td><b>108 (90.0%)</b></td><td>83.3% to 94.2%</td></tr>
<tr><td colspan="5"><b>🔕 Normal messages flagged</b></td></tr>
<tr><td>Bank, delivery and code notices, generated</td><td>1,542</td><td>585 (37.9%)</td><td><b>0 (0.0%)</b></td><td>0.0% to 0.2%</td></tr>
<tr><td>Hard notices that look like scams, invented</td><td>47</td><td>15 (31.9%)</td><td><b>4 (8.5%)</b></td><td>3.4% to 19.9%</td></tr>
<tr><td>Real personal messages from 2011</td><td>901</td><td>2 (0.2%)</td><td><b>6 (0.7%)</b></td><td>0.3% to 1.5%</td></tr>
<tr><td>The same personal messages with a link</td><td>901</td><td>37 (4.1%)</td><td><b>16 (1.8%)</b></td><td>1.1% to 2.9%</td></tr>
</table>
<!-- results:end -->

The training script measures these numbers and another script writes them here, nobody types them. The
likely range says how much luck could be in them: few messages give a wide range.

**Precision**, the share of flagged messages that really are spam, is 94.7% on the messages from 2011 (98.2%
with the old data only) and 86.2% on the hard cases (55.9% before). So the newer messages help a lot with
modern texts and cost a little on old ones.

The two numbers I trust least and most: the **zero** comes from notices made by the same generator as the
training, so it is too good. The **phishing from gateways** comes from another research group and was never
used for training.

## 🔬 Experiments

| Question | Answer |
|---|---|
| 🎭 Can a scammer disguise the words? | not with special letters any more, but [friendly words still help](docs/experiments.md#can-a-scammer-disguise-the-words) |
| 🔗 Is a friend's link mistaken for a scam? | it was, [13.2% before and 1.5% now](docs/experiments.md#is-a-friends-link-mistaken-for-a-scam) |
| ⚖️ What do fewer false alarms cost? | [caught scams](docs/experiments.md#what-do-fewer-false-alarms-cost), see the chart |
| 🧩 Which scams get through? | ["Hi, is this Anna?"](docs/experiments.md#which-scams-get-through) |
| 🎯 When it says 90%, is it 90%? | [yes, within five points](docs/experiments.md#when-it-says-90-is-it-90) |
| 📈 How much newer data is needed? | [about 3,000 messages](docs/experiments.md#how-much-newer-data-is-needed) |

![Fewer false alarms cost caught spam](docs/diagrams/false-alarm-price.svg)

## 🧪 Tests

| Level | What it checks | Command |
|---|---|---|
| Unit | words, scores, broken input, near-copies, links and numbers in the documents | `pytest` |
| Model | caught spam and false alarms stay above and below fixed floors | `python scripts/check_quality.py` |
| Container | verdicts, limits, rights and logs, seen from outside | `python scripts/check_container.py` |

GitHub runs all of them on every push to `main`, trains the model again and compares it with the table above.
What passed, and what could not be tested: [test results](docs/TEST_RESULTS.md)

## 👣 Rubaiya's Engineering Footprints

The path to this project, with its wrong turns. The [whole page](docs/FOOTPRINTS.md) takes five minutes.

| | |
|---|---|
| 🌱 **Curiosity Before Code** | Five questions, five experiments, and some tempting wrong answers |
| 🏺 **The Failure Museum** | Seven real defects behind good-looking numbers, from the dangerous recipe to the honest liar |
| 🎭 **Thinking Like a Scammer** | Which tricks were repaired, and which one still works |
| 💬 **What My Requests Changed** | Four requests that changed the direction |
| 🏢 **If This Guarded a Real Inbox** | Six steps before this could be trusted, in order |

## 🧠 Decisions and their price

| Decision | Why | The price |
|---|---|---|
| [A simple model](docs/adr/0001-a-simple-model.md) | it can explain every verdict exactly | it counts words, it does not understand sentences |
| [Limit the false alarms](docs/adr/0002-limit-false-alarms.md) | normal messages must not get lost | some scams get through |
| [No near-copies in the test](docs/adr/0003-no-near-copies.md) | copies make a model look better than it is | less impressive numbers |
| [Undo disguises first](docs/adr/0004-undisguise-first.md) | the model should read what a person reads | other alphabets become a mixture |
| [Friends send links too](docs/adr/0005-links-in-normal-messages.md) | the old data has almost no friendly links | fewer scams are caught |

## 🐞 What went wrong on the way

These are real defects that were found and fixed in this project:

| Defect | How it was found | What changed |
|---|---|---|
| One in ten friendly messages with a link was flagged | typing in what a friend would write | some training messages now contain a link |
| Word scores did not add up to the verdict | a test that did the sum | training and explaining cut words the same way |
| A plain login code was called spam | trying modern messages | genuine codes were removed from the scam reports |
| Cyrillic, bold and invisible letters hid a scam | disguising 1,000 scams on purpose | the message is turned into plain letters first |
| Half an emoji stopped a request with an error 500 | sending nonsense on purpose | broken text is refused with an explanation |
| The table compared with outdated numbers, 75% instead of 47% | a screenshot that disagreed | GitHub compares the table with a fresh training |

## 🔒 Security

Messages are never stored, not in a file, a log or an error answer. The container is reachable only from this
computer, has a read-only file system and does not run as root. There is no login, so please do not open it to
the internet. More: [security notes](SECURITY.md)

## 🚧 Limits and next steps

The most important limits: no real modern normal messages, English only, and links are not checked. One
friendly sentence can still hide a scam. The [full list](docs/LIMITATIONS.md) has real examples and says what
real use would need. The next idea is to compare a link with the company the message claims to come from.

## 🙋 Who made this

I am Rubaiya. I have a Master's degree in IT, I am based in Germany, and I am passionate about machine learning and
IT infrastructure. I chose this project, its rules and its direction. Claude, an AI assistant, designed and
wrote the code, the tests and the first version of the documents. What I have personally run and reviewed is
recorded in my [learning journal](docs/LEARNING_JOURNAL.md) and in [AI assistance](docs/AI_ASSISTANCE.md).

<details>
<summary>📁 Folders in this repository</summary>

```
src/spam_detector/  data, words, training, API and pages
data/               the messages from 2011, and where the others come from
experiments/        questions that were tested
scripts/            results table, quality floor, container check, game
reports/            the numbers of the last training
tests/              automatic tests
docs/               architecture, decisions, experiments, limits, pictures
```

</details>

<details>
<summary>📖 Data and sources</summary>

- [SMS Spam Collection](https://archive.ics.uci.edu/dataset/228/sms+spam+collection), 2011, CC BY 4.0
- [Smishing-Dataset-IMC25](https://github.com/reportsmishing/Smishing-Dataset-IMC25), CC BY 4.0
- [OpenTextShield](https://github.com/TelecomsXChangeAPi/OpenTextShield), MIT
- [NCSU SMS phishing](https://github.com/wspr-ncsu/sms-phishing), MIT
- [scikit-learn](https://scikit-learn.org/) and [FastAPI](https://fastapi.tiangolo.com/)

Thank you to the people who shared them. Citations and changes: [data/README.md](data/README.md)

</details>

[MIT License](LICENSE)
