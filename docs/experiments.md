# Experiments

Every question here got a script instead of an opinion. Most of them use real scam reports that were
used neither for training nor for the final test, so trying things out does not spoil the results.

## Can a scammer disguise the words?

`python experiments/evasion.py` takes 1,000 scams that the model catches, rewrites each one with a
trick and asks again. A person still reads the same message.

| Trick | Before, of 1,000 | Now, of 1,000 |
|---|---|---|
| nothing changed | 1000 | 1000 |
| Cyrillic letters that look the same | 692 | **1000** |
| bold letters | 715 | **1000** |
| invisible characters inside words | 810 | **1000** |
| digits for letters | 950 | 955 |
| dots inside words | 806 | 810 |
| a friendly sentence at the end | 567 | 568 |

**Before**, it was easy: the model looks words up in its vocabulary, and a disguised word is simply
not in there. **Now** every message is first turned into what a person reads: lookalike letters become
normal ones and invisible characters disappear.

**What it cost:** the model retrained for this step caught 6 fewer of the 2,859 reported scams in the final test and
4 fewer of the 1,221 gateway messages.

**What still works for a scammer:** a friendly sentence at the end. The model adds up the words, so
enough nice words outweigh the bad ones. That is a limit of this kind of model.

## What do fewer false alarms cost?

`python experiments/false_alarm_price.py`

![Allowing fewer false alarms lowers the share of caught spam](diagrams/false-alarm-price.svg)

| False alarms allowed | Threshold | Spam from 2011 caught | Modern scams caught |
|---|---|---|---|
| 1 in 1,000 | 0.995 | 69.5% | 76.6% |
| 2 in 1,000 | 0.987 | 80.0% | 82.2% |
| **5 in 1,000** | **0.950** | **87.1%** | **88.9%** |
| 10 in 1,000 | 0.852 | 91.2% | 92.7% |
| 20 in 1,000 | 0.713 | 93.3% | 94.7% |
| 50 in 1,000 | 0.410 | 95.8% | 96.9% |

The project uses 5 in 1,000. This is a choice about people, not about mathematics: how many real
messages may be lost to stop one more scam?

## Which scams get through?

`python experiments/scam_types.py`

![Bank scams are caught most often, wrong number scams least often](diagrams/scam-types.svg)

| Kind of scam | Caught | Reports |
|---|---|---|
| Bank | 96.1% | 2,205 |
| Phone company | 95.3% | 493 |
| Government | 93.1% | 464 |
| Parcel | 90.1% | 423 |
| Advertising | 84.8% | 387 |
| Other scams | 82.8% | 1,213 |
| Hey mum, hey dad | 52.9% | 17 |
| Wrong number | 38.2% | 68 |

"Hi, is this Anna?" is how a wrong number scam starts, and how a real wrong number starts too. No word
gives it away, so a filter that reads one message cannot solve this. The last two rows are small groups,
their numbers are rough.

## Is a friend's link mistaken for a scam?

`python experiments/friendly_links.py`

"Here is the recipe", plus a link. The first model called that spam. The reason was in the old data:
only 7 of 3,601 normal messages from 2011 contain a link, so the model had learned that a link means
spam. I had a link put into some of the normal training messages and looked at both sides:

| Training messages with a link | Flagged | Flagged with a link | New scams caught |
|---|---|---|---|
| 0% | 0.7% | 13.2% | 92.0% |
| 5% | 0.6% | 3.3% | 90.5% |
| **10%** | **0.7%** | **1.5%** | **90.6%** |
| 20% | 0.7% | 1.0% | 90.8% |

The project uses 10%. More than that changes little and moves further away from the real messages.

**What it cost** in the final test, which was not used for this choice: reported scams caught fell from
91.3% to 90.1%, and phishing from the gateways from 95.7% to 89.4%. That second price is higher than the
experiment suggested. I kept the choice, because changing it after looking at the final test would make
that test worthless.

## Does the model read, or only look for links?

`python experiments/without_links.py` removes the links and phone numbers from unused scam reports.

| Scam reports | Caught |
|---|---|
| as they are | 90.5% |
| without links | 88.8% |
| without links and phone numbers | 88.2% |

It reads the words. Links help, but most scams are recognised without them.

## Can the address give a scam away?

`python experiments/link_check.py`

The model only knows that there is a link. The link check looks at the address itself. It warns when a short
link hides where it leads, or when an address only resembles the name in the message, like
`royalmail-redelivery.co`. The rules were written with one half of the generated notices, and these numbers
come from the other half and from the other collections. The idea itself came from one of the hard scams, so that
row is the least independent one.

| Messages with an address | How many | Warned | Warned, and missed by the model |
|---|---:|---:|---:|
| Generated imitations of notices | 998 | 797 (79.9%) | 435 |
| Real phishing from SMS gateways | 1,221 | 130 (10.6%) | 8 |
| Hard scams, invented | 30 | 15 (50.0%) | 5 |
| Generated genuine notices | 586 | 6 (1.0%) | not a scam |
| Hard genuine notices, invented | 10 | 0 | not a scam |
| Real personal messages from 2011 | 207 | 0 | not a scam |

**Look at the second row.** On generated scams the check looks brilliant. On real phishing it helps only one
time in ten, because many real scammers use an address that has nothing to do with the name. So it is a hint
beside the verdict, and it never changes the verdict.

## When it says 90%, is it 90%?

`python experiments/calibration.py`

| The model says | On average | Really spam | Messages |
|---|---|---|---|
| 0% to 5% | 0% | 1% | 9,073 |
| 5% to 25% | 12% | 17% | 556 |
| 25% to 50% | 36% | 38% | 244 |
| 50% to 75% | 63% | 62% | 218 |
| 75% to 95% | 88% | 89% | 404 |
| 95% to 100% | 100% | 100% | 5,913 |

Yes, within five points everywhere. This holds for the training
mix, where almost half of the messages are spam. On a phone with less spam the real share would be
lower.

## How much newer data is needed?

`python experiments/learning_curve.py`

![Caught scams rise until about 3,000 newer messages and then stay level](diagrams/learning-curve.svg)

| Newer messages in training | New scams caught |
|---|---|
| 0 | 32.0% |
| 200 | 36.6% |
| 1,000 | 76.2% |
| 3,000 | 90.0% |
| 6,000 | 90.2% |
| 12,000 | 89.9% |

After about 3,000 messages more of the same data does not help. The
weak result at 200 has a reason: with only 100 notices, 5 in 1,000 means that not a single one may be
flagged, so the limit becomes very strict.

## How fast is it?

`python experiments/speed.py`, on a cloud computer with 4 processor cores

| Action | Typical time |
|---|---|
| load the model | 51 ms |
| judge and explain one message | 1.5 ms |
| judge 100 messages together | 14 ms |

The saved model takes 0.6 MB. No graphics card is needed.
