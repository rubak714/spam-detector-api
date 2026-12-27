# Known limits

## What the test cannot show

- **No real modern normal messages.** I found no openly licensed collection of real codes, delivery
  updates and bank alerts, so the ones here are generated. False alarms in real use could be higher.
- **The zero is too good.** The 1,542 notices in the test come from the same generator as the ones in the
  training. The 47 hard ones were written separately, and 4 of them were flagged.
- **The messages with a link are partly made up.** They are real personal messages from 2011, and a link was
  added to each one.
- **The final test was looked at more than once.** Its results led to two repairs: genuine login codes
  that people had reported as scams were removed, and a row for messages with a link was added. The settings
  themselves were always chosen on other messages.
- **Reported scams are the ones that people noticed.** Nobody reports a scam that fooled them completely.

## What the model gets wrong

<table>
<tr>
<th width="240" align="left">Message</th>
<th width="360" align="left">Verdict</th>
<th width="240" align="left">Why</th>
</tr>
<tr><td>"Royal Mail: We attempted delivery today. Reschedule and pay the £1.10 handling fee: royalmail-redelivery.co"</td><td>let through, with a link warning</td><td>the model does not know the ending <code>.co</code> and reads the address as ordinary words</td></tr>
<tr><td>"Your parcel is held at the depot. Pay the fee: http://ev.ri-track.com"</td><td>let through</td><td>too few suspicious words, and a link alone no longer decides</td></tr>
<tr><td>"FedEx: Package 7749 3021 8841 will be delivered Tue by end of day. Reply HELP for help."</td><td>flagged</td><td>a long number, a parcel and "reply" look like a scam</td></tr>
<tr><td>only a link, <code>https://www.bbc.co.uk/news/1</code></td><td>flagged</td><td>there are no words that could speak for it</td></tr>
</table>

- **Friendly words help a scammer.** One nice sentence at the end lets 432 of 1,000 caught scams through.
- **Wrong number scams** start like a real wrong number. Only 38% are caught.
- **The link check sees only the clumsy imitations.** It warned about 1 in 10 real phishing links. An address
  without any known name gets no warning, and no warning does not mean safe.
- **English only.** Other languages are judged, but nobody has tested how well.
- **It does not learn while it runs.** New kinds of scams need new data and new training.

## What is missing for real use

<table>
<tr>
<th width="240" align="left">Missing</th>
<th width="360" align="left">Why it matters</th>
<th width="240" align="left">A first step</th>
</tr>
<tr><td>Real modern messages</td><td>see above</td><td>a small collection from volunteers who agree to it</td></tr>
<tr><td>The real addresses of companies</td><td>the link check guesses from the words in the message</td><td>a list for the companies that scammers imitate most</td></tr>
<tr><td>A way to report mistakes</td><td>nobody notices when the model gets worse</td><td>an endpoint for corrections, with a rule for private messages</td></tr>
<tr><td>Login and request limits</td><td>anybody who reaches the API can use it</td><td>a proxy in front that does both</td></tr>
<tr><td>Encryption</td><td>messages could be read on the network</td><td>HTTPS in the same proxy</td></tr>
</table>

This is a learning project. Please do not let it delete anybody's messages.
