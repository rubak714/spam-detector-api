# Model card

One page about the model, in the form many machine learning teams use.

| | |
|---|---|
| **Job** | say whether an English text message is spam, and which words decided |
| **Kind** | logistic regression on TF-IDF values of words and word pairs |
| **Size** | 0.6 MB, about 1.5 ms for each message on one processor |
| **Good for** | learning, demos, a first sorting that a person checks |
| **Not for** | deleting messages, blocking people, other languages, e-mails |

## What it learned from

| Collection | Messages | Real? |
|---|---|---|
| SMS Spam Collection, 2011 | 4,080 | real |
| Scams that people reported, 2017 to 2024 | 6,164 | real |
| Bank, delivery and code notices | 6,164 | generated |

One in ten normal messages from 2011 got a link added, see
[the experiment](experiments.md#is-a-friends-link-mistaken-for-a-scam). Sources and licences are in
[data/README.md](../data/README.md).

## How the choices were made

- **Settings:** the best average precision in five-fold cross-validation, out of four combinations.
- **Limit:** a message is called spam from 95.0%. This is the lowest limit that flags at most 5 of 1,000
  normal messages in cross-validation, for old messages and for notices separately. It is never below 50%.
- **Final test:** 6,728 messages that no training step has seen, and 901 of them once more with a link.

## Results

See the [results table](../README.md#-results). GitHub trains the model again on every push. The push fails
if the results fall below a floor, or if the README shows different numbers.

## Whom could it hurt?

- A person whose bank or parcel message looks unusual, because it may be flagged.
- A person who writes in dialect or mixes languages. The test does not measure that group.
- A person who trusts a verdict too much. "Normal" does not mean safe, about one in ten reported scams
  gets through.
