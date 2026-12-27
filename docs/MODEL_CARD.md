# Model card

One page about the model, in the form many machine learning teams use.

<table>
<tr>
<th width="280" align="left"></th>
<th width="560" align="left"></th>
</tr>
<tr><td><b>Job</b></td><td>say whether an English text message is spam, and which words decided</td></tr>
<tr><td><b>Kind</b></td><td>logistic regression on TF-IDF values of words and word pairs</td></tr>
<tr><td><b>Size</b></td><td>0.6 MB, about 1.5 ms for each message on one processor</td></tr>
<tr><td><b>Good for</b></td><td>learning, demos, a first sorting that a person checks</td></tr>
<tr><td><b>Not for</b></td><td>deleting messages, blocking people, other languages, e-mails</td></tr>
</table>

## What it learned from

<table>
<tr>
<th width="240" align="left">Collection</th>
<th width="360" align="left">Messages</th>
<th width="240" align="left">Real?</th>
</tr>
<tr><td>SMS Spam Collection, 2011</td><td>4,080</td><td>real</td></tr>
<tr><td>Scams that people reported, 2017 to 2024</td><td>6,164</td><td>real</td></tr>
<tr><td>Bank, delivery and code notices</td><td>6,164</td><td>generated</td></tr>
</table>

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
