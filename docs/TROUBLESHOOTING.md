# Troubleshooting

```mermaid
flowchart TD
  A["It does not work"] --> B{"Does localhost:8000/health<br/>say ok?"}
  B -- no --> C{"Did the build finish?"}
  C -- no --> D["Building and training"]
  C -- yes --> E["Starting"]
  B -- yes --> F{"Is there an error code?"}
  F -- yes --> G["Requests"]
  F -- no --> H["Strange verdicts"]
  classDef ask fill:#DBEAFE,stroke:#1D4ED8,color:#111827
  classDef go fill:#FEF3C7,stroke:#B45309,color:#111827
  class A,B,C,F ask
  class D,E,G,H go
```

## Building and training

<table>
<tr>
<th width="240" align="left">What I see</th>
<th width="360" align="left">What it means</th>
<th width="240" align="left">What to do</th>
</tr>
<tr><td><code>HTTP Error 503</code> during the download</td><td>GitHub's file server is busy. The program already tried four times</td><td>wait a minute, start again</td></tr>
<tr><td><code>... is not the expected file</code></td><td>the downloaded file differs from the one this project was tested with</td><td>do not train with it, open an issue</td></tr>
<tr><td><code>No such file ... data/modern/scam_reports.csv</code></td><td>the newer messages are missing</td><td><code>python -m spam_detector.data</code></td></tr>
</table>

## Starting

<table>
<tr>
<th width="240" align="left">What I see</th>
<th width="360" align="left">What it means</th>
<th width="240" align="left">What to do</th>
</tr>
<tr><td><code>spam_detector.joblib is missing</code></td><td>there is no trained model yet</td><td><code>python -m spam_detector.train</code></td></tr>
<tr><td><code>was trained with scikit-learn ...</code></td><td>the model was made with another version of the library</td><td>train again</td></tr>
<tr><td><code>address already in use</code>, or <code>port is already allocated</code></td><td>another program uses port 8000</td><td>stop it, or start with <code>--port 8001</code></td></tr>
<tr><td><code>No module named 'spam_detector'</code></td><td>the virtual environment is not active, or the project is not installed in it</td><td>activate it, then <code>pip install -r requirements.txt -e ".[dev]"</code></td></tr>
</table>

With Docker, `docker compose ps` shows whether the container is healthy, and `docker compose logs --tail 30`
shows its last words. Messages never appear there.

## Requests

<table>
<tr>
<th width="280" align="left">Code</th>
<th width="560" align="left">Meaning</th>
</tr>
<tr><td>413</td><td>the request is larger than 3 MB</td></tr>
<tr><td>422</td><td>empty, too long, too many, or broken text. <code>detail</code> says which</td></tr>
</table>

More in [Using the API](API.md#when-something-is-wrong).

## Strange verdicts

1. Look at the word scores first: `python -m spam_detector.check "the message"`. They show what decided.
2. Compare the probability with the limit. 94% is "normal", because the limit is 95.0%.
3. Look at the [known limits](LIMITATIONS.md#what-the-model-gets-wrong). Many surprises are listed there.
