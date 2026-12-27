# Spam Detector API

**Is this text message a scam, and which words give it away?** This small program answers both questions. It
learned from real scams that people reported. It runs on one computer and costs 0 €.

[![CI](https://github.com/rubak714/spam-detector-api/actions/workflows/ci.yml/badge.svg)](https://github.com/rubak714/spam-detector-api/actions/workflows/ci.yml)
![Python 3.12 or newer](docs/badges/python.svg)
![Model with scikit-learn](docs/badges/scikit-learn.svg)
![Web with FastAPI](docs/badges/fastapi.svg)
![Docker Compose](docs/badges/docker.svg)
![Messages are never stored](docs/badges/privacy.svg)
[![License: MIT](docs/badges/license.svg)](LICENSE)

![Dashboard of the running program: 78 of 221 messages flagged, and the test results as coloured bars](docs/screenshots/dashboard.png)

> [!IMPORTANT]
> **This is a learning project.** I found no open collection of real modern bank and parcel messages, so those
> are made by a computer. Claude, an AI assistant, wrote the code and the documents. I say
> [exactly who did what](#-who-did-what).

⏱️ **In a hurry?** Look at the [results](#-results), or let me
[explain it to a 10-year-old](#-how-i-would-explain-it-to-a-10-year-old).

<br>

## 🌍 The real problem, and who it helps

"Your parcel could not be delivered. Pay the fee to reschedule." Many of us have seen a message like this. Some
people pay, and their money is gone. In the USA, people reported
[470 million dollars lost to scams that began with a text message](https://www.ftc.gov/news-events/data-visualizations/data-spotlight/2025/04/top-text-scams-2024)
in 2024. In Germany, the Federal Network Agency counted
[85,158 complaints about misused phone numbers](https://bundesnetzagentur.de/SharedDocs/Pressemitteilungen/EN/2026/20260209_Rufnummernmissbrauch.html)
in 2025, about calls and messages together.

### 💼 Who could use it

These are ideas for real use. No company uses this project today.

<table>
<tr>
<th width="280" align="left">Who has the problem</th>
<th width="560" align="left">How this could help</th>
</tr>
<tr>
<td><b>People with a phone</b></td>
<td>see which words are suspicious before they tap on a link</td>
</tr>
<tr>
<td><b>Banks and parcel services</b></td>
<td>sort the messages that worried customers send in, the worst ones first</td>
</tr>
<tr>
<td><b>Phone companies</b></td>
<td>check many messages quickly: 100 of them take about 14 milliseconds</td>
</tr>
<tr>
<td><b>Teams with private data</b></td>
<td>keep everything on their own computer, because no message is sent to another company</td>
</tr>
</table>

What the numbers show: 90 of 100 reported scams are caught, and fewer than 1 of 100 normal personal messages is
flagged by mistake. How much money that would save, I do not know, because nobody has measured it.

<br>

## 🧒 How I would explain it to a 10-year-old

![Two letters arrive, a robot gives points to the words, one letter goes into the red box and one into the green box](docs/diagrams/letter-helper.svg)

Imagine a letter comes to your home. It says: "You won a prize! Give me your key, then I will bring it to you."

Would you give away your key? Of course not! It is a trick.

On a phone, tricks like this come every day. So I have a little helper that reads the letter first.

**How does the helper know?** \
It gives points to every word. "Won" gets bad points. "Click" gets bad points too. "Ready" gets good points. Then
it counts. Too many bad points? The helper says: "Look out!"

**Who told it which words are bad?** \
Nobody! It looked at many thousands of letters. On each one stood "trick" or "no trick". After a while it saw which
words the tricks like to use. You learn animals the same way: you see many dogs, and then you know a dog.

**Is the helper always right?** \
No. If 10 tricks come, it finds 9. One gets past. So you still have to think, and you can always ask a grown-up.

**Then why does it not shout "Look out!" every time?** \
Because then you would also throw away the letter from your grandma.

<br>

## 👀 What it does

It shows the answer, and the reason for it. Red words speak for spam, teal words speak against it.

<table>
<tr>
<th width="420" align="left">One message, word by word</th>
<th width="420" align="left">Many messages, the worst first</th>
</tr>
<tr>
<td><img src="docs/screenshots/one-message.png" alt="A parcel scam with the suspicious words in red"></td>
<td><img src="docs/screenshots/inbox.png" alt="Six messages sorted by suspicion, three of them marked as spam"></td>
</tr>
</table>

### 🔗 It also looks at the address

Some scams use calm words, and the word points are not enough. Then the address can still give them away.
`royalmail-redelivery.co` is not Royal Mail. This is only a hint, and it never changes the answer.

<img src="docs/screenshots/link-warning.png" width="560" alt="A message with 43 percent spam probability is let through, but a warning says that the address only resembles Royal Mail">

<details>
<summary>📱 A normal message, and the page on a phone at night</summary>

<br>

<table>
<tr>
<th width="420" align="left">A normal message</th>
<th width="420" align="left">On a phone, dark</th>
</tr>
<tr>
<td><img src="docs/screenshots/normal-message.png" alt="A message about a late train, marked as normal"></td>
<td><img src="docs/screenshots/phone-dark.png" width="300" alt="The same page on a small dark screen"></td>
</tr>
</table>

</details>

All pictures show the running program.

<br>

## 🧩 How it works

The upper half happens once: the program learns. The lower half happens for every message.

![Block diagram: three collections are cleaned, a model is trained and tested, then a message passes five steps from plain letters to an answer](docs/diagrams/how-it-works.svg)

Want to know more? [Architecture](docs/ARCHITECTURE.md) · [Model card](docs/MODEL_CARD.md)

### 🧠 Every choice has a price

A choice makes one thing better and another thing worse. Both belong in the table.

<table>
<tr>
<th width="240" align="left">What was chosen</th>
<th width="360" align="left">Why</th>
<th width="240" align="left">The price</th>
</tr>
<tr>
<td><a href="docs/adr/0001-a-simple-model.md">A simple model</a></td>
<td>it can show the points of every word</td>
<td>it counts words, it does not understand sentences</td>
</tr>
<tr>
<td><a href="docs/adr/0002-limit-false-alarms.md">Few false alarms</a></td>
<td>a lost message from the bank is worse than one more scam</td>
<td>some scams get through</td>
</tr>
<tr>
<td><a href="docs/adr/0003-no-near-copies.md">No copies in the test</a></td>
<td>a test with known questions is too easy</td>
<td>the numbers look less impressive</td>
</tr>
<tr>
<td><a href="docs/adr/0004-undisguise-first.md">Undo disguises first</a></td>
<td>scammers hide words behind strange letters</td>
<td>it works only for English</td>
</tr>
<tr>
<td><a href="docs/adr/0005-links-in-normal-messages.md">Friends send links too</a></td>
<td>the old messages had almost no friendly links</td>
<td>fewer scams are caught</td>
</tr>
<tr>
<td><a href="docs/adr/0006-link-check-beside-the-verdict.md">The address is only a hint</a></td>
<td>everybody can understand the reason</td>
<td>it notices only 1 in 10 real scam links</td>
</tr>
</table>

<br>

## 📊 Results

The test works like an exam: the program had never seen these messages before.

![Bars for eight groups of messages, before and after learning from newer messages. Reported modern scams caught rise from 46.8 to 90.1 percent](docs/diagrams/results.svg)

📈 **Old lessons are not enough.** With messages from 2011 only, it found fewer than half of the modern scams.

🔗 **One weak spot was repaired.** Friendly messages with a link were flagged in 10.3% of the cases, now in 1.8%. The
price: it catches fewer phishing texts from SMS gateways, 89.4% instead of 95.7%.

⚠️ **The 0.0% is too good to be true.** Those bank and parcel messages come from the same generator as the ones it
learned from. The 8.5% on the hard ones is more honest.

<details>
<summary>🔢 All numbers as a table</summary>

<br>

"Likely range" shows how much luck could be in a number. Few messages mean a wide range. A script writes this table
after every training, nobody types it.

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

**Why not simply "accuracy"?** Only 13% of the messages from 2011 are spam. A program that never says "spam" would be
87% accurate, and useless.

**Precision** answers another question: how many of the flagged messages really are spam? On the messages from 2011
it is 94.7%, on the hard cases 86.2%.

</details>

### 🔬 Small experiments

Each question got its own experiment, and anybody can repeat it.

<table>
<tr>
<th width="400" align="left">Question</th>
<th width="440" align="left">Short answer</th>
</tr>
<tr>
<td>🎭 <a href="docs/experiments.md#can-a-scammer-disguise-the-words">Can a scammer hide the words?</a></td>
<td>not with strange letters any more, but one friendly sentence still helps</td>
</tr>
<tr>
<td>🔗 <a href="docs/experiments.md#is-a-friends-link-mistaken-for-a-scam">Is a friend's link a problem?</a></td>
<td>it was, and now it is rare</td>
</tr>
<tr>
<td>👀 <a href="docs/experiments.md#can-the-address-give-a-scam-away">Can the address give a scam away?</a></td>
<td>sometimes: 1 in 10 real phishing texts</td>
</tr>
<tr>
<td>⚖️ <a href="docs/experiments.md#what-do-fewer-false-alarms-cost">What do fewer false alarms cost?</a></td>
<td>more scams get through</td>
</tr>
<tr>
<td>🧩 <a href="docs/experiments.md#which-scams-get-through">Which scam is the hardest?</a></td>
<td>"Hi, is this Anna?", because a real wrong number sounds the same</td>
</tr>
<tr>
<td>📈 <a href="docs/experiments.md#how-much-newer-data-is-needed">How many newer messages are needed?</a></td>
<td>about 3,000, more changes little</td>
</tr>
</table>

<br>

## 🧰 Tools I used, and why each one

Every tool has one clear job here.

<table>
<tr>
<th width="240" align="left">Tool</th>
<th width="360" align="left">Its job in this project</th>
<th width="240" align="left">Why this one</th>
</tr>
<tr>
<td><b>Python</b></td>
<td>the language of everything here</td>
<td>most machine learning tools speak it</td>
</tr>
<tr>
<td><b>scikit-learn</b></td>
<td>learns which words belong to spam</td>
<td>small, free, needs no graphics card</td>
</tr>
<tr>
<td><b>FastAPI</b></td>
<td>takes a message and sends back the answer</td>
<td>checks the input and writes its own help page</td>
</tr>
<tr>
<td><b>Docker</b></td>
<td>packs the program with all its parts</td>
<td>it runs the same way on every computer</td>
</tr>
<tr>
<td><b>pytest</b> and <b>Ruff</b></td>
<td>run the automatic tests and look for untidy code</td>
<td>a mistake shows up before anybody uses it</td>
</tr>
<tr>
<td><b>GitHub Actions</b></td>
<td>trains and tests again after every change</td>
<td>the numbers in this README cannot get old unnoticed</td>
</tr>
<tr>
<td><b>pip-audit</b></td>
<td>looks for known security holes in the parts</td>
<td>one command, no account</td>
</tr>
</table>

<br>

## 🚀 Try it yourself

You need [Docker](https://docs.docker.com/get-started/get-docker/). The first start takes a few minutes, because the
program downloads the messages and learns from them.

```bash
git clone https://github.com/rubak714/spam-detector-api
cd spam-detector-api
docker compose up -d --build --wait
```

Now open <http://localhost:8000>. Only your own computer can reach it. This was tested on Linux. Windows and macOS
should work the same way with Docker Desktop, but I have not tried that yet.

Something does not work? The [troubleshooting page](docs/TROUBLESHOOTING.md) goes through it step by step.

<details>
<summary>🐍 Without Docker</summary>

<br>

You need Python 3.12 or newer.

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt -e ".[dev]"
python -m spam_detector.data         # downloads the newer messages, about 25 MB
python -m spam_detector.train        # learns, about 20 seconds
uvicorn spam_detector.api:app
```

</details>

<details>
<summary>🔌 Ask it from another program</summary>

<br>

```bash
curl localhost:8000/predict -H 'Content-Type: application/json' \
  -d '{"text": "WINNER! Claim your £1000 prize now, call 09061701461"}'
```

```jsonc
{
  "label": "spam",
  "spam_probability": 0.99996,
  "threshold": 0.94996,            // spam from here on
  "spam_words": ["09061701461", "call", "claim", "prize", "your"],
  "baseline": -3.5535,             // the points before the first word
  "words": [{ "text": "WINNER", "start": 0, "end": 6, "score": 0.96 } /* one for each word */],
  "link_warnings": []
}
```

Many messages at once, errors and an example in Python: [using the API](docs/API.md)

</details>

### 🎮 Beat the program

Ten messages, five of them scams. You decide first, then the program answers. It needs the setup without Docker.

```bash
python scripts/quiz.py --round 3
```

```
2. Your iCloud storage is full. Photos will be deleted in 48h. Get 50GB free: icloud-storage-renewal.com
   Is it a scam? (y/n) y
   It is a scam. The model said scam.
```

<br>

## 🌱 What I learned, and my proof

### 🐞 What went wrong on the way

The mistakes taught more than the good numbers. Each of these really happened here.

<table>
<tr>
<th width="240" align="left">What went wrong</th>
<th width="360" align="left">How it was found</th>
<th width="240" align="left">What changed</th>
</tr>
<tr>
<td>A friend's recipe link was called spam</td>
<td>typing in what a friend would write</td>
<td>some normal messages in the training now have a link</td>
</tr>
<tr>
<td>A plain login code was called spam</td>
<td>trying modern messages</td>
<td>real codes were taken out of the scam reports</td>
</tr>
<tr>
<td>The points of the words did not add up</td>
<td>a test that did the sum</td>
<td>learning and explaining now cut words the same way</td>
</tr>
<tr>
<td>Strange letters hid a scam</td>
<td>disguising 1,000 scams on purpose</td>
<td>the program turns them into plain letters first</td>
</tr>
<tr>
<td>Half an emoji stopped the program</td>
<td>sending nonsense on purpose</td>
<td>broken text gets a clear answer</td>
</tr>
<tr>
<td>This README showed an old number, 75% instead of 47%</td>
<td>a picture that disagreed</td>
<td>GitHub compares the numbers after every change</td>
</tr>
</table>

The whole way with its wrong turns: [Rubaiya's Engineering Footprints](docs/FOOTPRINTS.md)

### ✍️ My proof

What I have run, changed and understood myself goes into my [learning journal](docs/LEARNING_JOURNAL.md). Only I write
there, with a date. It has eight exercises and **no entry yet**.

<br>

## 🚧 What is left

- **Real modern messages.** Without them, nobody knows how many false alarms there would be in real life.
- **More than counting words.** One friendly sentence can still hide a scam.
- **More languages.** It learned only English.
- **A login.** Anybody who can reach the program can use it. Please do not open it to the internet.

More in [known limits](docs/LIMITATIONS.md), [security](SECURITY.md) and
[what was tested and what was not](docs/TEST_RESULTS.md).

<br>

## 🙋 Who did what

I am Rubaiya. I have a Master's degree in IT, I am based in Germany, and I am passionate about machine learning and
IT infrastructure.

<table>
<tr>
<th width="420" align="left">Rubaiya</th>
<th width="420" align="left">Claude, an AI assistant by Anthropic</th>
</tr>
<tr>
<td>chose the project, its rules and its direction</td>
<td>found the data, and designed and wrote the code</td>
</tr>
<tr>
<td>asked for real problems, simple words and honest credit</td>
<td>ran the tests and experiments, drew the pictures</td>
</tr>
<tr>
<td>owns this repository and answers for it</td>
<td>wrote the first version of all texts, in my voice</td>
</tr>
<tr>
<td>still open: my own runs and my review</td>
<td>cannot fill in my proof</td>
</tr>
</table>

Part by part, with what I have reviewed so far: [AI assistance](docs/AI_ASSISTANCE.md)

<details>
<summary>📁 Folders in this repository</summary>

<br>

```
src/spam_detector/  data, words, training, link check, API and pages
data/               the messages from 2011, and where the others come from
experiments/        questions that were tested
scripts/            results, badges, quality floor, container check, game
reports/            the numbers of the last training
tests/              automatic tests
docs/               architecture, decisions, experiments, limits, pictures
```

</details>

<details>
<summary>📖 Where the messages come from</summary>

<br>

- [SMS Spam Collection](https://archive.ics.uci.edu/dataset/228/sms+spam+collection), 2011, CC BY 4.0
- [Smishing-Dataset-IMC25](https://github.com/reportsmishing/Smishing-Dataset-IMC25), CC BY 4.0
- [OpenTextShield](https://github.com/TelecomsXChangeAPi/OpenTextShield), MIT
- [NCSU SMS phishing](https://github.com/wspr-ncsu/sms-phishing), MIT

Thank you to the people who shared them. Citations and changes: [data/README.md](data/README.md)

</details>

[MIT License](LICENSE)
