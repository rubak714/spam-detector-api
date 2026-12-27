# Test results

Run by Claude on 27 December 2026, on Linux in a cloud computer. GitHub repeats the automatic parts on every
push to `main`.

## Automatic tests

`pytest`: 197 passed, 0 failed. GitHub runs them on Linux and on Windows. They need no download, because they
train on a small invented collection.

<table>
<tr>
<th width="60" align="left">ID</th>
<th width="300" align="left">What is checked</th>
<th width="380" align="left">Expected</th>
<th width="100" align="left">Status</th>
</tr>
<tr><td>U1</td><td>word scores plus <code>baseline</code></td><td>exactly the log-odds of the model</td><td>pass, failed in the first version</td></tr>
<tr><td>U2</td><td>a word marked in the answer</td><td>stands at that place in the original message, also after undisguising</td><td>pass</td></tr>
<tr><td>U3</td><td>40 requests from eight senders at once</td><td>everybody gets their own answer</td><td>pass</td></tr>
<tr><td>U4</td><td>half a character, or a number that is not a number</td><td>refused with 422</td><td>pass, crashed with 500 before</td></tr>
<tr><td>U5</td><td>an error answer</td><td>never contains the message</td><td>pass, failed before</td></tr>
<tr><td>U6</td><td>a message that contains HTML</td><td>shown as text, not run by the page</td><td>pass</td></tr>
<tr><td>U7</td><td>random text of all kinds</td><td>the tokenizer never crashes</td><td>pass</td></tr>
<tr><td>U8</td><td>near-copies</td><td>never on both sides of the split</td><td>pass</td></tr>
<tr><td>U9</td><td>a busy download server</td><td>four attempts, then a clear error</td><td>pass, one attempt before</td></tr>
<tr><td>U10</td><td>results table in the README</td><td>equal to the last training run</td><td>pass</td></tr>
<tr><td>U12</td><td>genuine and imitated addresses</td><td>only the imitated ones get a warning</td><td>pass</td></tr>
<tr><td>U11</td><td>links and jump links in all documents</td><td>lead somewhere</td><td>pass</td></tr>
</table>

## The model

`python scripts/check_quality.py` stops a model that is worse than these floors:

<table>
<tr>
<th width="80" align="left">Collection</th>
<th width="480" align="left">Caught, at least</th>
<th width="280" align="left">Flagged, at most</th>
</tr>
<tr><td>Scams people reported</td><td>89%</td><td></td></tr>
<tr><td>Phishing from gateways</td><td>87%</td><td></td></tr>
<tr><td>Messages from 2011</td><td>85%</td><td>1.5%</td></tr>
<tr><td>The same personal messages with a link</td><td></td><td>5%</td></tr>
<tr><td>Generated notices</td><td></td><td>0.5%</td></tr>
<tr><td>Hard notices</td><td></td><td>15%</td></tr>
</table>

The floor for the gateways was 93% until 26 December. I lowered it together with
[decision 0005](adr/0005-links-in-normal-messages.md), which has a price, and not to hide a failure.

## The container

`python scripts/check_container.py` looks at the running container from outside.

<table>
<tr>
<th width="80" align="left">ID</th>
<th width="480" align="left">Expected</th>
<th width="280" align="left">Status</th>
</tr>
<tr><td>C1</td><td>a scam is called spam, a login code is let through</td><td>pass</td></tr>
<tr><td>C2</td><td>an empty message is refused with 422, a huge one with 413</td><td>pass</td></tr>
<tr><td>C3</td><td>the server does not run as root</td><td>pass</td></tr>
<tr><td>C4</td><td>nobody can change files inside</td><td>pass</td></tr>
<tr><td>C5</td><td>messages do not appear in the logs</td><td>pass</td></tr>
</table>

`pip-audit`: no known security problems in the packages on this date.

## Not tested

<table>
<tr>
<th width="280" align="left">What</th>
<th width="560" align="left">Why</th>
</tr>
<tr><td>Docker Desktop on Windows or macOS</td><td>no such computer was available. GitHub runs only the Python tests on Windows</td></tr>
<tr><td>Many users for a long time</td><td>outside the goal</td></tr>
<tr><td>Real messages of today</td><td>there is no open collection, see <a href="LIMITATIONS.md">limits</a></td></tr>
<tr><td>Other languages</td><td>the model only learned English</td></tr>
<tr><td>Screen readers</td><td>the pages use normal headings, labels and buttons, but nobody has listened to them</td></tr>
</table>
