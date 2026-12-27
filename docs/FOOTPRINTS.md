# 👣 Rubaiya's Engineering Footprints

A finished project shows the answer. This page shows the way there: the questions, the wrong turns and the
price of the repairs. Every claim links to an experiment, a test or a decision.

> [!NOTE]
> Where it says "I", it was my request or my responsibility. Claude, an AI assistant, ran the experiments and
> wrote this page from the records of the project. My own runs belong in the
> [learning journal](LEARNING_JOURNAL.md).

| | |
|---|---|
| 🌱 [Curiosity Before Code](#-curiosity-before-code) | 🏺 [The Failure Museum](#-the-failure-museum) |
| 🔍 [My Inner Detective](#-my-inner-detective) | 🎭 [Thinking Like a Scammer](#-thinking-like-a-scammer) |
| 💬 [What My Requests Changed](#-what-my-requests-changed) | 🏢 [If This Guarded a Real Inbox](#-if-this-guarded-a-real-inbox) |
| 🎒 [Things I Wish I Knew Before Starting](#-things-i-wish-i-knew-before-starting) | |

## 🌱 Curiosity Before Code

| Question | Tempting answer | What the experiment said |
|---|---|---|
| Is a model from 2011 good enough? | spam is spam | [no, it catches 47% of the reported modern scams](../README.md#-results) |
| Does more data always help? | of course | [after about 3,000 newer messages almost nothing changes](experiments.md#how-much-newer-data-is-needed) |
| Does the model only look for links? | probably | [no, without links it still catches 89% instead of 91%](experiments.md#does-the-model-read-or-only-look-for-links) |
| When it says 90%, is it 90%? | it is only a number | [yes, within five points](experiments.md#when-it-says-90-is-it-90) |
| Which scam is the hardest? | the clever bank scam | [the wrong number: "Hi, is this Anna?"](experiments.md#which-scams-get-through) |

## 🏺 The Failure Museum

Real defects of this project. Nothing here was staged.

| Exhibit | What it looked like | What it really was | Found by |
|---|---|---|---|
| 🍲 **The dangerous recipe** | 0.7% false alarms, a fine number | add a link to the same messages and 10.3% are flagged. The old data has almost no links between friends | typing in what a friend would write |
| 🧮 **The wrong receipt** | nice scores for every word | they did not add up to the verdict, because training and explaining cut words differently | a test that did the sum |
| 🕰️ **The time traveller** | good results on the old test | a login code was flagged and a parcel scam got through. The test was as old as the training data | trying messages of today |
| 🔑 **The honest liar** | "Your verification code is 482913" is spam | people had reported genuine codes as scams, and the model believed them | reading the training data |
| 🪶 **The nervous limit** | perfectly separated training data | the limit fell to 0.6%, so a message that was 99% normal could be called spam | a very small collection in an experiment |
| ✂️ **Half a character** | a server with green tests | half an emoji crashed the answer | sending nonsense on purpose |
| 📰 **Yesterday's numbers** | a tidy results table | one repair had changed the older model too, and the table still showed its old score, 75% instead of 47% | a dashboard screenshot that disagreed with the README |

They have one thing in common: before each discovery, **the numbers looked good**. The last one now has a guard.
GitHub trains the model on every push and compares the result with the README.

## 🔍 My Inner Detective

The verdict looks wrong. Where do I begin?

```mermaid
flowchart TD
  A[The verdict looks wrong] --> B{Are the word scores plausible?}
  B -- "no, a harmless word is red" --> C{Is the word common in the training data?}
  C -- "yes, but only in spam" --> C1[the data is one-sided, like the links]
  C -- no --> C2[the word is rare, its score is a guess]
  B -- "yes" --> D{Is the probability near the limit?}
  D -- yes --> D1[a close call, the limit decided]
  D -- no --> E{Was the message cut into the right words?}
  E -- no --> E1[a link or number was not recognised]
  E -- yes --> F1[counting words is not enough here]
  classDef ask fill:#DBEAFE,stroke:#1D4ED8,color:#111827
  classDef end1 fill:#FEF3C7,stroke:#B45309,color:#111827
  class A,B,C,D,E ask
  class C1,C2,D1,E1,F1 end1
```

**The game.** Ten messages, five of them scams. The player decides first, then the model:

```bash
python scripts/quiz.py --round 3
```

The same round gives two people the same messages, so they can compare.

## 🎭 Thinking Like a Scammer

A filter is only as good as the person who tries to get around it. So 1,000 caught scams were disguised in six
ways, see [the experiment](experiments.md#can-a-scammer-disguise-the-words).

| Trick | Before | Now |
|---|---|---|
| lookalike letters, bold letters, invisible characters | up to 31% slipped through | none |
| one friendly sentence at the end | 43% slip through | 43% slip through |

The first row was a bug that could be repaired. The second row is how this kind of model works, and I would
rather show it than hide it.

## 💬 What My Requests Changed

I did not write the code, but some of my requests changed the direction:

| I asked | What happened |
|---|---|
| to follow the [Karpathy guidelines](../CLAUDE.md) | word pairs had not helped on the old data, so they were removed. They came back later, when newer data showed that they do help |
| for honest contribution sections | every part now says who made it and who checked it |
| to keep working after the first version was finished | the model met modern messages for the first time, and failed. That led to the newer data |
| for this project to follow the pattern of my measurement lab | while the screenshots were made, the outdated numbers and the problem with links were found |

## 🏢 If This Guarded a Real Inbox

In this order:

1. **Collect real modern messages**, from volunteers who know what happens with them.
2. **Move, never delete.** A flagged message goes to a folder that the person can open.
3. **Let people correct it**, and look at the corrections every week.
4. **Know the real addresses of companies.** A bank does not live at `secure-login.info`, and the link check
   can only guess that from the words.
5. **Add login, limits and encryption** in front of the API.
6. **Watch the share of flagged messages.** If it jumps, either the scammers or the model have changed.

## 🎒 Things I Wish I Knew Before Starting

- A good number on an old test says little about today.
- The training data teaches everything that is in it, also the mistakes of the people who labelled it.
- "Accuracy 87%" can be reached by a model that never says "spam".
- What is missing in the data matters as much as what is there. Seven links in 3,601 messages were the whole
  problem.
- Every repair has a price. It should stand next to the repair.
