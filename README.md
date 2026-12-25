# 📩 Spam Detector API

**Send it a text message. It tells you whether it is spam, and which words gave it away.**

[![CI](https://github.com/rubak714/spam-detector-api/actions/workflows/ci.yml/badge.svg)](https://github.com/rubak714/spam-detector-api/actions/workflows/ci.yml)

![The demo page marks the words that pushed a message towards spam](docs/demo.png)

Built with Python, scikit-learn, FastAPI and Docker.
[Run it](#run-it) · [Results](#results) · [Limits](#limits) · [How this was built, honestly](#how-this-was-built-honestly)

## 👋 Hi, I am Rubaiya

I have a Master's degree in IT, I am based in Germany, and I am passionate about machine learning
and IT infrastructure. This project has a bit of both: a small model, and the API and container
that let other software use it.

On 1,021 messages it had never seen, it caught **109 of 120 spam messages** and wrongly flagged
**1 of 901 normal ones**. It also gets some things wrong, and those are listed under
[Limits](#limits).

> **Before you read on:** Claude, an AI assistant, wrote the code, tests and docs here.
> [Who did what](#how-this-was-built-honestly) is further down.

## Run it

With Docker (the model is trained while the image builds):

```bash
docker build -t spam-detector-api .
docker run --rm -p 8000:8000 spam-detector-api
```

Or with Python 3.12 or newer:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -e ".[dev]"
python -m spam_detector.train        # about 10 seconds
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
  "spam_probability": 0.9989,
  "threshold": 0.5316,
  "spam_words": ["09061701461", "£1000", "claim", "your", "call"],
  "baseline": -5.1142,
  "words": [{ "text": "WINNER", "start": 0, "end": 6, "score": 0.7866 } /* one per word */]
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

Only 13% of the messages are spam, so a model that never says "spam" is already about 87% accurate.
That is why precision (how many flagged messages really are spam) and recall (how much of the spam is
caught) matter here, not accuracy.

Scores on 1,021 held-out messages, 120 of them spam:

| Model | Precision | Recall | Spam missed | False alarms | Accuracy |
| --- | --- | --- | --- | --- | --- |
| Never says spam | none | 0% | 120 | 0 | 88.2% |
| This model, usual 0.5 threshold | 98.2% | 90.8% | 11 | 2 | 98.7% |
| **This model, chosen threshold (0.53)** | **99.1%** | **90.8%** | **11** | **1** | **98.8%** |

With only 120 spam messages in the test set, recall is uncertain: the 95% interval is roughly 84% to
95%. The two thresholds differ by a single message, so that gap is not evidence that one is better.
The full output is in [reports/metrics.json](reports/metrics.json).

## How it works

- **No near-copies across the split.** The dataset repeats messages, some differing only in a phone
  number. Left in, copies of test messages would be in the training set and inflate the score.
  Merging them takes the data from 5,574 to 5,101 messages, before a split with equal spam shares.
- **Links, prices and phone numbers become shared tokens.** The model learns "contains a phone
  number", not one particular number. In cross-validation this raised average precision from 0.969
  (scikit-learn's default words) to 0.983. Word pairs were tried too, did not help and were left out.
- **The threshold is chosen, not assumed.** A lost real message is worse than a spam that gets
  through, so training picks the threshold that catches the most spam at 99% precision, using
  cross-validated predictions on the training data. The test set is scored once, at the end.
- **Explanations are exact.** TF-IDF plus logistic regression is linear, so each word's share of the
  log-odds can be read off. `baseline` plus all word scores equals the model's output; a test checks it.

## Limits

- The messages are in English and were published in 2011. Newer scams look different: "Your parcel
  is held at the depot. Pay the fee: http://post-redelivery.info/a1" scores 0.44 and gets through.
- Short messages with a code can be flagged by mistake: "Your verification code is 482913" scores
  0.80. Real use would need recent messages of both kinds in the training data.
- Spam that reads like a normal message ("Sorry I missed your call let's talk when you have the
  time. I'm on 07090201529") accounts for much of what it misses.

## How this was built (honestly)

The idea comes from a list of weekend coding projects. I chose it, asked for a more advanced version
than the list described, and had Claude build it.

| Job | Claude | Me |
| --- | :---: | :---: |
| Picked the project and asked for more than the basic version | | ✅ |
| Chose the coding guidelines in [CLAUDE.md](CLAUDE.md) | | ✅ |
| Asked for an open record of who did what | | ✅ |
| Chose the upgrades: word scores, demo page, near-copy removal, tuned threshold | ✅ | |
| Wrote the code, tests, Dockerfile and docs | ✅ | |
| Trained the model and ran the tests and container behind the numbers above | ✅ | |
| Owns this repository | | ✅ |

The longer version is in [docs/how-this-was-built.md](docs/how-this-was-built.md).

## Tests

```bash
pytest
ruff check .
```

The tests train on a small invented corpus, so they do not need the dataset or a saved model. CI
also builds the image, starts the container and sends it a message.

## Data

SMS Spam Collection by Tiago Almeida and José María Gómez Hidalgo, [CC BY 4.0](data/README.md).
