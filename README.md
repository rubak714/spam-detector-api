# 📩 Spam Detector API

**Send it a text message. It tells you whether it is spam, and which words gave it away.**

[![CI](https://github.com/rubak714/spam-detector-api/actions/workflows/ci.yml/badge.svg)](https://github.com/rubak714/spam-detector-api/actions/workflows/ci.yml)

![The demo page marks the words that pushed a message towards spam](docs/screenshots/one-message.png)

Built with Python, scikit-learn, FastAPI and Docker.
[Run it](#run-it) · [Results](#results) · [Limits](#limits) · [How this was built, honestly](#how-this-was-built-honestly)

## 👋 Hi, I am Rubaiya

I have a Master's degree in IT, I am based in Germany, and I am passionate about machine learning
and IT infrastructure. This project has a bit of both: a small model, and the API and container
that let other software use it.

The first version learned only from messages published in 2011. It missed most modern scams and
flagged real verification codes. This version also learns from newer messages. On ones it had never
seen, it catches **91% of reported modern scams**, up from 47%. It still gets things wrong, and
[Limits](#limits) says where.

> **Before you read on:** Claude, an AI assistant, wrote the code, tests and docs here.
> [Who did what](#how-this-was-built-honestly) is further down.

## Run it

With Docker (the data is downloaded and the model trained while the image builds):

```bash
docker build -t spam-detector-api .
docker run --rm -p 8000:8000 spam-detector-api
```

Or with Python 3.12 or newer:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -e ".[dev]"
python -m spam_detector.data         # downloads the newer messages, about 25 MB
python -m spam_detector.train        # about 20 seconds
uvicorn spam_detector.api:app
```

Open <http://localhost:8000> for the demo page or <http://localhost:8000/docs> for the API docs.

## Use it

```bash
curl localhost:8000/predict -H 'Content-Type: application/json' \
  -d '{"text": "WINNER! Claim your £1000 prize now, call 09061701461"}'
```

```jsonc
{
  "text": "WINNER! Claim your £1000 prize now, call 09061701461",
  "label": "spam",
  "spam_probability": 0.99995,
  "threshold": 0.9424,
  "spam_words": ["09061701461", "call", "claim", "prize", "your"],
  "baseline": -3.5597,
  "words": [{ "text": "WINNER", "start": 0, "end": 6, "score": 0.9622 } /* one per word */]
}
```

(Numbers shortened here.)

| Endpoint | What it does |
| --- | --- |
| `POST /predict` | One message, with word scores |
| `POST /predict/batch` | Up to 100 messages, without word scores |
| `GET /metrics` | How the loaded model was chosen and how it scored |
| `GET /health` | Used by the container health check |

## Results

Accuracy hides the problem here: only 13% of the 2011 messages are spam, so a model that never says
"spam" is already about 87% accurate on them. These are the counts that matter instead: how much
spam is caught (recall), and how many normal messages are wrongly flagged.

Both columns use the same training code and the same rule for the threshold. Only the training
messages differ.

<!-- results:start -->
| Messages the model has never seen | How many | 2011 data only | With newer data | Likely range |
|---|---|---|---|---|
| **🎣 Spam caught** | | | | |
| Real modern scams that people reported | 2,859 | 1,339 (46.8%) | **2,609 (91.3%)** | 90.2% to 92.2% |
| Real phishing from public SMS gateways | 1,221 | 891 (73.0%) | **1,169 (95.7%)** | 94.5% to 96.7% |
| Hard modern scams, invented | 38 | 19 (50.0%) | **29 (76.3%)** | 60.8% to 87.0% |
| Real spam from 2011 | 120 | 109 (90.8%) | **108 (90.0%)** | 83.3% to 94.2% |
| **🔕 Normal messages flagged** | | | | |
| Bank, delivery and code notices, generated | 1,542 | 585 (37.9%) | **0 (0.0%)** | 0.0% to 0.2% |
| Hard notices that look like scams, invented | 47 | 15 (31.9%) | **4 (8.5%)** | 3.4% to 19.9% |
| Real personal messages from 2011 | 901 | 2 (0.2%) | **6 (0.7%)** | 0.3% to 1.5% |
| The same personal messages with a link | 901 | 37 (4.1%) | **93 (10.3%)** | 8.5% to 12.5% |
<!-- results:end -->

Precision, the share of flagged messages that really are spam, went from 98.2% to 94.7% on the 2011
messages and from 55.9% to 87.9% on the hard modern ones.

So the newer messages help a lot with modern texts and cost a little on old ones. The full output is
in [reports/metrics.json](reports/metrics.json).

How far to trust this:

- **The zero is too good.** Those 1,542 notices come from the same generator as the training
  notices. The 47 hard ones were written separately, and 4 of them were flagged. That is the more
  realistic number.
- **The gateway phishing is the most independent test of real scams.** It comes from a different
  research group and none of it is used for training.
- **The test messages were scored twice.** The first run showed that plain verification codes were
  still flagged, because people had reported genuine ones as scams. Those reports were then removed
  from both training and test, and nothing was changed after the second run.

## How it works

- **No near-copies across the split.** The collections repeat messages, some differing only in a
  phone number. Near-identical ones are merged before splitting, and training messages that match any
  test message are dropped.
- **Links, prices and phone numbers become shared tokens.** The model learns "contains a phone
  number", not one particular number.
- **Word pairs earn their place now.** On the 2011 messages alone they did not help. With the newer
  ones they raise average precision in cross-validation from 0.993 to 0.997.
- **The threshold limits false alarms.** It is set so that at most 1 in 200 normal messages is
  flagged in cross-validation, for the personal messages and the notices separately.
- **Explanations are exact.** TF-IDF plus logistic regression is linear, so each word's share of the
  log-odds can be read off. `baseline` plus all word scores equals the model's output; a test checks
  it.

## Limits

- **No real modern normal messages.** No openly licensed collection of real codes, delivery updates
  and bank alerts turned up in the search. The modern normal messages here are generated,
  so false alarms in real use could be higher.
- **Wording still matters.** "Your parcel is held at the depot. Pay the fee: [link]" is caught, but
  "Royal Mail: We attempted delivery today. Reschedule and pay the £1.10 handling fee:
  royalmail-redelivery.co" gets through.
- **Some real notices are flagged,** such as "FedEx: Package 7749 3021 8841 will be delivered Tue by
  end of day. Reply HELP for help."
- **It does not check links.** A real and a fake address look the same to it.
- **English only.**

## How this was built (honestly)

The idea comes from a list of weekend coding projects. I chose it, asked for a more advanced version
than the list described, and had Claude build it.

| Job | Claude | Me |
| --- | :---: | :---: |
| Picked the project and asked for more than the basic version | | ✅ |
| Chose the coding guidelines in [CLAUDE.md](CLAUDE.md) | | ✅ |
| Asked for an open record of who did what | | ✅ |
| Chose the upgrades and the newer data | ✅ | |
| Wrote the code, tests, Dockerfile and docs | ✅ | |
| Trained the model and ran the tests and container behind the numbers above | ✅ | |
| Owns this repository | | ✅ |

The longer version is in [docs/how-this-was-built.md](docs/how-this-was-built.md).

## Tests

```bash
pytest
ruff check .
```

The tests train on a small invented corpus, so they do not need the data or a saved model. CI also
builds the image, starts the container and sends it a message.

## Data

Four public collections, with thanks to the people who shared them. Sources, licences and what was
changed are in [data/README.md](data/README.md).
