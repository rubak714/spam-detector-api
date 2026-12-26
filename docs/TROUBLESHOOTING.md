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

| What I see | What it means | What to do |
|---|---|---|
| `HTTP Error 503` during the download | GitHub's file server is busy. The program already tried four times | wait a minute, start again |
| `... is not the expected file` | the downloaded file differs from the one this project was tested with | do not train with it, open an issue |
| `No such file ... data/modern/scam_reports.csv` | the newer messages are missing | `python -m spam_detector.data` |

## Starting

| What I see | What it means | What to do |
|---|---|---|
| `spam_detector.joblib is missing` | there is no trained model yet | `python -m spam_detector.train` |
| `was trained with scikit-learn ...` | the model was made with another version of the library | train again |
| `address already in use`, or `port is already allocated` | another program uses port 8000 | stop it, or start with `--port 8001` |
| `No module named 'spam_detector'` | the virtual environment is not active, or the project is not installed in it | activate it, then `pip install -r requirements.txt -e ".[dev]"` |

With Docker, `docker compose ps` shows whether the container is healthy, and `docker compose logs --tail 30`
shows its last words. Messages never appear there.

## Requests

| Code | Meaning |
|---|---|
| 413 | the request is larger than 3 MB |
| 422 | empty, too long, too many, or broken text. `detail` says which |

More in [Using the API](API.md#when-something-is-wrong).

## Strange verdicts

1. Look at the word scores first: `python -m spam_detector.check "the message"`. They show what decided.
2. Compare the probability with the limit. 94% is "normal", because the limit is 95.0%.
3. Look at the [known limits](LIMITATIONS.md#what-the-model-gets-wrong). Many surprises are listed there.
