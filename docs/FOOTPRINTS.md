# 👣 Rubaiya's Engineering Footprints

A finished project shows the answer. This page shows the way there: the questions, the wrong turns and the
price of the repairs. Every claim links to an experiment, a test or a decision.

> [!NOTE]
> Where it says "I", it was my request or my responsibility. Claude, an AI assistant, ran the experiments and
> wrote this page from the records of the project. My own runs belong in the
> [learning journal](LEARNING_JOURNAL.md).

<table>
<tr>
<th width="280" align="left"></th>
<th width="560" align="left"></th>
</tr>
<tr><td>🌱 <a href="#-curiosity-before-code">Curiosity Before Code</a></td><td>🏺 <a href="#-the-failure-museum">The Failure Museum</a></td></tr>
<tr><td>🔍 <a href="#-my-inner-detective">My Inner Detective</a></td><td>🎭 <a href="#-thinking-like-a-scammer">Thinking Like a Scammer</a></td></tr>
<tr><td>💬 <a href="#-what-my-requests-changed">What My Requests Changed</a></td><td>🏢 <a href="#-if-this-guarded-a-real-inbox">If This Guarded a Real Inbox</a></td></tr>
<tr><td>🎒 <a href="#-things-i-wish-i-knew-before-starting">Things I Wish I Knew Before Starting</a></td><td></td></tr>
</table>

## 🌱 Curiosity Before Code

<table>
<tr>
<th width="240" align="left">Question</th>
<th width="360" align="left">Tempting answer</th>
<th width="240" align="left">What the experiment said</th>
</tr>
<tr><td>Is a model from 2011 good enough?</td><td>spam is spam</td><td><a href="../README.md#-results">no, it catches 47% of the reported modern scams</a></td></tr>
<tr><td>Does more data always help?</td><td>of course</td><td><a href="experiments.md#how-much-newer-data-is-needed">after about 3,000 newer messages almost nothing changes</a></td></tr>
<tr><td>Does the model only look for links?</td><td>probably</td><td><a href="experiments.md#does-the-model-read-or-only-look-for-links">no, without links it still catches 89% instead of 91%</a></td></tr>
<tr><td>When it says 90%, is it 90%?</td><td>it is only a number</td><td><a href="experiments.md#when-it-says-90-is-it-90">yes, within five points</a></td></tr>
<tr><td>Which scam is the hardest?</td><td>the clever bank scam</td><td><a href="experiments.md#which-scams-get-through">the wrong number: "Hi, is this Anna?"</a></td></tr>
</table>

## 🏺 The Failure Museum

Real defects of this project. Nothing here was staged.

<table>
<tr>
<th width="240" align="left">Exhibit</th>
<th width="220" align="left">What it looked like</th>
<th width="190" align="left">What it really was</th>
<th width="190" align="left">Found by</th>
</tr>
<tr><td>🍲 <b>The dangerous recipe</b></td><td>0.7% false alarms, a fine number</td><td>add a link to the same messages and 10.3% are flagged. The old data has almost no links between friends</td><td>typing in what a friend would write</td></tr>
<tr><td>🧮 <b>The wrong receipt</b></td><td>nice scores for every word</td><td>they did not add up to the verdict, because training and explaining cut words differently</td><td>a test that did the sum</td></tr>
<tr><td>🕰️ <b>The time traveller</b></td><td>good results on the old test</td><td>a login code was flagged and a parcel scam got through. The test was as old as the training data</td><td>trying messages of today</td></tr>
<tr><td>🔑 <b>The honest liar</b></td><td>"Your verification code is 482913" is spam</td><td>people had reported genuine codes as scams, and the model believed them</td><td>reading the training data</td></tr>
<tr><td>🪶 <b>The nervous limit</b></td><td>perfectly separated training data</td><td>the limit fell to 0.6%, so a message that was 99% normal could be called spam</td><td>a very small collection in an experiment</td></tr>
<tr><td>✂️ <b>Half a character</b></td><td>a server with green tests</td><td>half an emoji crashed the answer</td><td>sending nonsense on purpose</td></tr>
<tr><td>📰 <b>Yesterday's numbers</b></td><td>a tidy results table</td><td>one repair had changed the older model too, and the table still showed its old score, 75% instead of 47%</td><td>a dashboard screenshot that disagreed with the README</td></tr>
</table>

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

<table>
<tr>
<th width="240" align="left">Trick</th>
<th width="360" align="left">Before</th>
<th width="240" align="left">Now</th>
</tr>
<tr><td>lookalike letters, bold letters, invisible characters</td><td>up to 31% slipped through</td><td>none</td></tr>
<tr><td>one friendly sentence at the end</td><td>43% slip through</td><td>43% slip through</td></tr>
</table>

The first row was a bug that could be repaired. The second row is how this kind of model works, and I would
rather show it than hide it.

## 💬 What My Requests Changed

I did not write the code, but some of my requests changed the direction:

<table>
<tr>
<th width="280" align="left">I asked</th>
<th width="560" align="left">What happened</th>
</tr>
<tr><td>to follow the <a href="../CLAUDE.md">Karpathy guidelines</a></td><td>word pairs had not helped on the old data, so they were removed. They came back later, when newer data showed that they do help</td></tr>
<tr><td>for honest contribution sections</td><td>every part now says who made it and who checked it</td></tr>
<tr><td>to keep working after the first version was finished</td><td>the model met modern messages for the first time, and failed. That led to the newer data</td></tr>
<tr><td>for this project to follow the pattern of my measurement lab</td><td>while the screenshots were made, the outdated numbers and the problem with links were found</td></tr>
</table>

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
