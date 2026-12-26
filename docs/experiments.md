# Experiments

Every question here got a script instead of an opinion. All of them use real scam reports that were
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
| digits for letters | 950 | 958 |
| dots inside words | 806 | 782 |
| a friendly sentence at the end | 567 | 581 |

**Before**, it was easy: the model looks words up in its vocabulary, and a disguised word is simply
not in there. **Now** every message is first turned into what a person reads: lookalike letters become
normal ones and invisible characters disappear.

**What it cost:** the retrained model catches 6 fewer of the 2,859 reported scams in the final test and
4 fewer of the 1,221 gateway messages.

**What still works for a scammer:** a friendly sentence at the end. The model adds up the words, so
enough nice words outweigh the bad ones. That is a limit of this kind of model.

## What do fewer false alarms cost?

`python experiments/false_alarm_price.py`

![Allowing fewer false alarms lowers the share of caught spam](diagrams/false-alarm-price.svg)

| False alarms allowed | Threshold | Spam from 2011 caught | Modern scams caught |
|---|---|---|---|
| 1 in 1,000 | 0.990 | 74.1% | 81.0% |
| 2 in 1,000 | 0.976 | 82.9% | 85.7% |
| **5 in 1,000** | **0.946** | **86.6%** | **89.6%** |
| 10 in 1,000 | 0.838 | 91.0% | 93.1% |
| 20 in 1,000 | 0.671 | 93.7% | 95.0% |
| 50 in 1,000 | 0.362 | 96.0% | 97.2% |

The project uses 5 in 1,000. This is a choice about people, not about mathematics: how many real
messages may be lost to stop one more scam?

## Which scams get through?

`python experiments/scam_types.py`

![Bank scams are caught most often, wrong number scams least often](diagrams/scam-types.svg)

| Kind of scam | Caught | Reports |
|---|---|---|
| Bank | 96.7% | 2,205 |
| Phone company | 95.3% | 493 |
| Government | 94.8% | 464 |
| Parcel | 92.4% | 423 |
| Advertising | 87.1% | 387 |
| Other scams | 85.7% | 1,213 |
| Hey mum, hey dad | 58.8% | 17 |
| Wrong number | 41.2% | 68 |

"Hi, is this Anna?" is how a wrong number scam starts, and how a real wrong number starts too. No word
gives it away, so a filter that reads one message cannot solve this. The last two rows are small groups,
their numbers are rough.

## Does the model read, or only look for links?

`python experiments/without_links.py` removes the links and phone numbers from unused scam reports.

| Scam reports | Caught |
|---|---|
| as they are | 92.0% |
| without links | 88.1% |
| without links and phone numbers | 87.4% |

It reads the words. Links help, but most scams are recognised without them.

## When it says 90%, is it 90%?

`python experiments/calibration.py`

| The model says | On average | Really spam | Messages |
|---|---|---|---|
| 0% to 5% | 0% | 1% | 9,085 |
| 5% to 25% | 12% | 18% | 589 |
| 25% to 50% | 37% | 41% | 219 |
| 50% to 75% | 63% | 68% | 196 |
| 75% to 95% | 88% | 89% | 385 |
| 95% to 100% | 100% | 100% | 5,934 |

Yes, within a few points, and it is a little too careful in the middle. This holds for the training
mix, where almost half of the messages are spam. On a phone with less spam the real share would be
lower.

## How much newer data is needed?

`python experiments/learning_curve.py`

![Caught scams rise until about 3,000 newer messages and then stay level](diagrams/learning-curve.svg)

| Newer messages in training | New scams caught |
|---|---|
| 0 | 75.4% |
| 200 | 41.4% |
| 1,000 | 80.3% |
| 3,000 | 91.0% |
| 6,000 | 91.4% |
| 12,000 | 90.2% |

After about 3,000 messages more of the same data does not help. The drop at 200 is real: with only 100
notices, 5 in 1,000 means that not a single one may be flagged, so the threshold becomes very strict.
And the 75.4% without newer data is not a bargain, because that model also flags two of three genuine
notices.

## How fast is it?

`python experiments/speed.py`, on a cloud computer with 4 processor cores

| Action | Typical time |
|---|---|
| load the model | 55 ms |
| judge and explain one message | 1.6 ms |
| judge 100 messages together | 15 ms |

The saved model takes 0.6 MB. No graphics card is needed.
