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

| Message | Verdict | Why |
|---|---|---|
| "Royal Mail: We attempted delivery today. Reschedule and pay the £1.10 handling fee: royalmail-redelivery.co" | let through, with a link warning | the model does not know the ending `.co` and reads the address as ordinary words |
| "Your parcel is held at the depot. Pay the fee: http://ev.ri-track.com" | let through | too few suspicious words, and a link alone no longer decides |
| "FedEx: Package 7749 3021 8841 will be delivered Tue by end of day. Reply HELP for help." | flagged | a long number, a parcel and "reply" look like a scam |
| only a link, `https://www.bbc.co.uk/news/1` | flagged | there are no words that could speak for it |

- **Friendly words help a scammer.** One nice sentence at the end lets 432 of 1,000 caught scams through.
- **Wrong number scams** start like a real wrong number. Only 38% are caught.
- **The link check sees only the clumsy imitations.** It warned about 1 in 10 real phishing links. An address
  without any known name gets no warning, and no warning does not mean safe.
- **English only.** Other languages are judged, but nobody has tested how well.
- **It does not learn while it runs.** New kinds of scams need new data and new training.

## What is missing for real use

| Missing | Why it matters | A first step |
|---|---|---|
| Real modern messages | see above | a small collection from volunteers who agree to it |
| The real addresses of companies | the link check guesses from the words in the message | a list for the companies that scammers imitate most |
| A way to report mistakes | nobody notices when the model gets worse | an endpoint for corrections, with a rule for private messages |
| Login and request limits | anybody who reaches the API can use it | a proxy in front that does both |
| Encryption | messages could be read on the network | HTTPS in the same proxy |

This is a learning project. Please do not let it delete anybody's messages.
