# Technical decisions

Each record explains one choice: the problem, the alternatives, the reason and the price.

<table>
<tr>
<th width="240" align="left">Record</th>
<th width="360" align="left">Decision</th>
<th width="240" align="left">The price</th>
</tr>
<tr><td><a href="adr/0001-a-simple-model.md">0001</a></td><td>A simple model that can explain itself</td><td>it counts words, it does not understand sentences</td></tr>
<tr><td><a href="adr/0002-limit-false-alarms.md">0002</a></td><td>The limit protects normal messages</td><td>some scams get through</td></tr>
<tr><td><a href="adr/0003-no-near-copies.md">0003</a></td><td>No near-copies in the test</td><td>a smaller test and less impressive numbers</td></tr>
<tr><td><a href="adr/0004-undisguise-first.md">0004</a></td><td>Read a message like a person first</td><td>other alphabets become a mixture</td></tr>
<tr><td><a href="adr/0005-links-in-normal-messages.md">0005</a></td><td>Friends send links too</td><td>fewer scams are caught</td></tr>
<tr><td><a href="adr/0006-link-check-beside-the-verdict.md">0006</a></td><td>The link check gives a hint, not a verdict</td><td>it sees only one in ten real phishing links</td></tr>
</table>

I chose the project and asked for more than its basic version. Claude made these six decisions while building
it. I have not reviewed them yet, see [AI assistance](AI_ASSISTANCE.md).
