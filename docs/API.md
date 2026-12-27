# Using the API

Start the server first, see the [README](../README.md#-try-it-yourself). An interactive page with every endpoint
is at <http://localhost:8000/docs>.

<table>
<tr>
<th width="280" align="left">Endpoint</th>
<th width="560" align="left">What it does</th>
</tr>
<tr><td><code>POST /predict</code></td><td>judges one message and gives every word a score</td></tr>
<tr><td><code>POST /predict/batch</code></td><td>judges up to 100 messages, without word scores</td></tr>
<tr><td><code>GET /metrics</code></td><td>how the model was chosen and how it scored in the final test</td></tr>
<tr><td><code>GET /stats</code></td><td>how many messages this server has judged since it started</td></tr>
<tr><td><code>GET /health</code></td><td>says <code>ok</code> when the model is loaded</td></tr>
</table>

## One message

```bash
curl localhost:8000/predict -H 'Content-Type: application/json' \
  -d '{"text": "WINNER! Claim your £1000 prize now, call 09061701461"}'
```

```jsonc
{
  "text": "WINNER! Claim your £1000 prize now, call 09061701461",
  "label": "spam",                 // or "ham", the usual name for a normal message
  "spam_probability": 0.99996,
  "threshold": 0.94996,            // spam from here on
  "spam_words": ["09061701461", "call", "claim", "prize", "your"],
  "baseline": -3.5535,
  "words": [{ "text": "WINNER", "start": 0, "end": 6, "score": 0.96 } /* one for each word */],
  "link_warnings": []
}
```

The numbers are shortened here. `start` and `end` say where a word stands in `text`, so a program can
mark it. `link_warnings` names addresses that deserve a second look, each with a reason, and never changes the
label. `baseline` plus all scores is the log-odds, and `1 / (1 + e^-logodds)` is the probability.

## Many messages

```bash
curl localhost:8000/predict/batch -H 'Content-Type: application/json' \
  -d '{"texts": ["See you at 7", "You won a prize, call 09061701461"]}'
```

## When something is wrong

<table>
<tr>
<th width="240" align="left">Code</th>
<th width="360" align="left">Reason</th>
<th width="240" align="left">What to do</th>
</tr>
<tr><td>413</td><td>the request is larger than 3 MB</td><td>send fewer messages at once</td></tr>
<tr><td>422</td><td>empty message, more than 2,000 characters, more than 100 messages, or broken text</td><td>read <code>detail</code>, it names the field and the problem</td></tr>
</table>

An error never repeats the message. It could be private, or huge.

## From Python

```python
import json
import urllib.request

request = urllib.request.Request(
    "http://localhost:8000/predict",
    data=json.dumps({"text": "Your verification code is 482913"}).encode(),
    headers={"Content-Type": "application/json"},
)
with urllib.request.urlopen(request) as response:
    print(json.load(response)["label"])  # ham
```

## Without a server

```bash
python -m spam_detector.check "Your verification code is 482913"
```
