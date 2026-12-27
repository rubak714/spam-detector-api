# Learning journal

This page is for my own runs and my own words. An entry appears only after I have done the exercise on my own
computer, with its date. No AI assistant may write one. **There is no entry yet.**

## Exercises

Each one takes 5 to 20 minutes and has something to find out.

<table>
<tr>
<th width="40" align="left">#</th>
<th width="270" align="left">Exercise</th>
<th width="270" align="left">Command</th>
<th width="260" align="left">What I want to be able to explain</th>
</tr>
<tr><td>1</td><td>Start the project and check three messages from my head</td><td><code>docker compose up -d --build --wait</code></td><td>what the red and teal words mean</td></tr>
<tr><td>2</td><td>Add up the word scores of one message by hand</td><td><code>python -m spam_detector.check "..."</code></td><td>how a sum becomes a probability</td></tr>
<tr><td>3</td><td>Play one round against the model</td><td><code>python scripts/quiz.py --round 3</code></td><td>which clue I used and the model did not</td></tr>
<tr><td>4</td><td>Write a scam that the model lets through</td><td>the page at <a href="http://localhost:8000">http://localhost:8000</a></td><td>why it did not notice</td></tr>
<tr><td>5</td><td>Write a harmless message that it flags</td><td>the same page</td><td>which word is to blame, and where it learned that</td></tr>
<tr><td>6</td><td>Allow 20 false alarms in 1,000 instead of 5, and train again</td><td><code>MAX_FALSE_ALARM_RATE</code> in <code>train.py</code></td><td>what I win and what I lose</td></tr>
<tr><td>7</td><td>Break one test on purpose and read its message</td><td><code>pytest</code></td><td>what this test protects</td></tr>
<tr><td>8</td><td>Repeat one experiment and compare the numbers</td><td><code>python experiments/friendly_links.py</code></td><td>whether I would have decided the same</td></tr>
</table>

## Questions for later

- Which of the [six decisions](TECHNICAL_DECISIONS.md) would I make differently?
- Which of my assumptions turned out to be wrong?
- What can I now explain without looking it up?
