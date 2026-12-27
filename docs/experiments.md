# Experiments

Every question here got a script instead of an opinion. Most of them use real scam reports that were
used neither for training nor for the final test, so trying things out does not spoil the results.

## Can a scammer disguise the words?

`python experiments/evasion.py` takes 1,000 scams that the model catches, rewrites each one with a
trick and asks again. A person still reads the same message.

<table>
<tr>
<th width="240" align="left">Trick</th>
<th width="360" align="left">Before, of 1,000</th>
<th width="240" align="left">Now, of 1,000</th>
</tr>
<tr><td>nothing changed</td><td>1000</td><td>1000</td></tr>
<tr><td>Cyrillic letters that look the same</td><td>692</td><td><b>1000</b></td></tr>
<tr><td>bold letters</td><td>715</td><td><b>1000</b></td></tr>
<tr><td>invisible characters inside words</td><td>810</td><td><b>1000</b></td></tr>
<tr><td>digits for letters</td><td>950</td><td>955</td></tr>
<tr><td>dots inside words</td><td>806</td><td>810</td></tr>
<tr><td>a friendly sentence at the end</td><td>567</td><td>568</td></tr>
</table>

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

<table>
<tr>
<th width="240" align="left">False alarms allowed</th>
<th width="220" align="left">Threshold</th>
<th width="190" align="left">Spam from 2011 caught</th>
<th width="190" align="left">Modern scams caught</th>
</tr>
<tr><td>1 in 1,000</td><td>0.995</td><td>69.5%</td><td>76.6%</td></tr>
<tr><td>2 in 1,000</td><td>0.987</td><td>80.0%</td><td>82.2%</td></tr>
<tr><td><b>5 in 1,000</b></td><td><b>0.950</b></td><td><b>87.1%</b></td><td><b>88.9%</b></td></tr>
<tr><td>10 in 1,000</td><td>0.852</td><td>91.2%</td><td>92.7%</td></tr>
<tr><td>20 in 1,000</td><td>0.713</td><td>93.3%</td><td>94.7%</td></tr>
<tr><td>50 in 1,000</td><td>0.410</td><td>95.8%</td><td>96.9%</td></tr>
</table>

The project uses 5 in 1,000. This is a choice about people, not about mathematics: how many real
messages may be lost to stop one more scam?

## Which scams get through?

`python experiments/scam_types.py`

![Bank scams are caught most often, wrong number scams least often](diagrams/scam-types.svg)

<table>
<tr>
<th width="240" align="left">Kind of scam</th>
<th width="360" align="left">Caught</th>
<th width="240" align="left">Reports</th>
</tr>
<tr><td>Bank</td><td>96.1%</td><td>2,205</td></tr>
<tr><td>Phone company</td><td>95.3%</td><td>493</td></tr>
<tr><td>Government</td><td>93.1%</td><td>464</td></tr>
<tr><td>Parcel</td><td>90.1%</td><td>423</td></tr>
<tr><td>Advertising</td><td>84.8%</td><td>387</td></tr>
<tr><td>Other scams</td><td>82.8%</td><td>1,213</td></tr>
<tr><td>Hey mum, hey dad</td><td>52.9%</td><td>17</td></tr>
<tr><td>Wrong number</td><td>38.2%</td><td>68</td></tr>
</table>

"Hi, is this Anna?" is how a wrong number scam starts, and how a real wrong number starts too. No word
gives it away, so a filter that reads one message cannot solve this. The last two rows are small groups,
their numbers are rough.

## Is a friend's link mistaken for a scam?

`python experiments/friendly_links.py`

"Here is the recipe", plus a link. The first model called that spam. The reason was in the old data:
only 7 of 3,601 normal messages from 2011 contain a link, so the model had learned that a link means
spam. I had a link put into some of the normal training messages and looked at both sides:

<table>
<tr>
<th width="240" align="left">Training messages with a link</th>
<th width="220" align="left">Flagged</th>
<th width="190" align="left">Flagged with a link</th>
<th width="190" align="left">New scams caught</th>
</tr>
<tr><td>0%</td><td>0.7%</td><td>13.2%</td><td>92.0%</td></tr>
<tr><td>5%</td><td>0.6%</td><td>3.3%</td><td>90.5%</td></tr>
<tr><td><b>10%</b></td><td><b>0.7%</b></td><td><b>1.5%</b></td><td><b>90.6%</b></td></tr>
<tr><td>20%</td><td>0.7%</td><td>1.0%</td><td>90.8%</td></tr>
</table>

The project uses 10%. More than that changes little and moves further away from the real messages.

**What it cost** in the final test, which was not used for this choice: reported scams caught fell from
91.3% to 90.1%, and phishing from the gateways from 95.7% to 89.4%. That second price is higher than the
experiment suggested. I kept the choice, because changing it after looking at the final test would make
that test worthless.

## Does the model read, or only look for links?

`python experiments/without_links.py` removes the links and phone numbers from unused scam reports.

<table>
<tr>
<th width="280" align="left">Scam reports</th>
<th width="560" align="left">Caught</th>
</tr>
<tr><td>as they are</td><td>90.5%</td></tr>
<tr><td>without links</td><td>88.8%</td></tr>
<tr><td>without links and phone numbers</td><td>88.2%</td></tr>
</table>

It reads the words. Links help, but most scams are recognised without them.

## Can the address give a scam away?

`python experiments/link_check.py`

The model only knows that there is a link. The link check looks at the address itself. It warns when a short
link hides where it leads, or when an address only resembles the name in the message, like
`royalmail-redelivery.co`. The rules were written with one half of the generated notices, and these numbers
come from the other half and from the other collections. The idea itself came from one of the hard scams, so that
row is the least independent one.

<table>
<tr>
<th width="240" align="left">Messages with an address</th>
<th width="220" align="left">How many</th>
<th width="190" align="left">Warned</th>
<th width="190" align="left">Warned, and missed by the model</th>
</tr>
<tr><td>Generated imitations of notices</td><td>998</td><td>797 (79.9%)</td><td>435</td></tr>
<tr><td>Real phishing from SMS gateways</td><td>1,221</td><td>130 (10.6%)</td><td>8</td></tr>
<tr><td>Hard scams, invented</td><td>30</td><td>15 (50.0%)</td><td>5</td></tr>
<tr><td>Generated genuine notices</td><td>586</td><td>6 (1.0%)</td><td>not a scam</td></tr>
<tr><td>Hard genuine notices, invented</td><td>10</td><td>0</td><td>not a scam</td></tr>
<tr><td>Real personal messages from 2011</td><td>207</td><td>0</td><td>not a scam</td></tr>
</table>

**Look at the second row.** On generated scams the check looks brilliant. On real phishing it helps only one
time in ten, because many real scammers use an address that has nothing to do with the name. So it is a hint
beside the verdict, and it never changes the verdict.

## When it says 90%, is it 90%?

`python experiments/calibration.py`

<table>
<tr>
<th width="240" align="left">The model says</th>
<th width="220" align="left">On average</th>
<th width="190" align="left">Really spam</th>
<th width="190" align="left">Messages</th>
</tr>
<tr><td>0% to 5%</td><td>0%</td><td>1%</td><td>9,073</td></tr>
<tr><td>5% to 25%</td><td>12%</td><td>17%</td><td>556</td></tr>
<tr><td>25% to 50%</td><td>36%</td><td>38%</td><td>244</td></tr>
<tr><td>50% to 75%</td><td>63%</td><td>62%</td><td>218</td></tr>
<tr><td>75% to 95%</td><td>88%</td><td>89%</td><td>404</td></tr>
<tr><td>95% to 100%</td><td>100%</td><td>100%</td><td>5,913</td></tr>
</table>

Yes, within five points everywhere. This holds for the training
mix, where almost half of the messages are spam. On a phone with less spam the real share would be
lower.

## How much newer data is needed?

`python experiments/learning_curve.py`

![Caught scams rise until about 3,000 newer messages and then stay level](diagrams/learning-curve.svg)

<table>
<tr>
<th width="280" align="left">Newer messages in training</th>
<th width="560" align="left">New scams caught</th>
</tr>
<tr><td>0</td><td>32.0%</td></tr>
<tr><td>200</td><td>36.6%</td></tr>
<tr><td>1,000</td><td>76.2%</td></tr>
<tr><td>3,000</td><td>90.0%</td></tr>
<tr><td>6,000</td><td>90.2%</td></tr>
<tr><td>12,000</td><td>89.9%</td></tr>
</table>

After about 3,000 messages more of the same data does not help. The
weak result at 200 has a reason: with only 100 notices, 5 in 1,000 means that not a single one may be
flagged, so the limit becomes very strict.

## How fast is it?

`python experiments/speed.py`, on a cloud computer with 4 processor cores

<table>
<tr>
<th width="280" align="left">Action</th>
<th width="560" align="left">Typical time</th>
</tr>
<tr><td>load the model</td><td>51 ms</td></tr>
<tr><td>judge and explain one message</td><td>1.5 ms</td></tr>
<tr><td>judge 100 messages together</td><td>14 ms</td></tr>
</table>

The saved model takes 0.6 MB. No graphics card is needed.
