# Architecture

The project has two halves. **Learning** happens once, while the container image is built.
**Answering** happens for every message and never changes the model.

![Learning above, answering below](diagrams/how-it-works.svg)

## The parts

<table>
<tr>
<th width="280" align="left">Part</th>
<th width="560" align="left">Job</th>
</tr>
<tr><td><a href="../src/spam_detector/data.py"><code>data.py</code></a></td><td>downloads the collections, checks them, removes near-copies, splits them</td></tr>
<tr><td><a href="../src/spam_detector/text.py"><code>text.py</code></a></td><td>turns a message into words and remembers where each one stands</td></tr>
<tr><td><a href="../src/spam_detector/train.py"><code>train.py</code></a></td><td>trains, chooses the limit, tests, writes <code>reports/metrics.json</code></td></tr>
<tr><td><a href="../src/spam_detector/model.py"><code>model.py</code></a></td><td>saves and loads the model, explains a verdict word by word</td></tr>
<tr><td><a href="../src/spam_detector/api.py"><code>api.py</code></a></td><td>answers requests and shows the three pages</td></tr>
<tr><td><a href="../src/spam_detector/links.py"><code>links.py</code></a></td><td>warns about hidden or imitated addresses, beside the verdict</td></tr>
<tr><td><a href="../src/spam_detector/stats.py"><code>stats.py</code></a></td><td>counts verdicts for the dashboard, in memory, without the messages</td></tr>
<tr><td><a href="../src/spam_detector/check.py"><code>check.py</code></a></td><td>does the same as the API for one message in the terminal</td></tr>
</table>

Training and answering share `text.py`. If they cut words differently, the explanations would be wrong,
and that [really happened once](FOOTPRINTS.md#-the-failure-museum).

## The way of the data

```mermaid
flowchart LR
  A["Messages from 2011<br/>in the repository"] --> M
  B["Scam reports<br/>downloaded"] --> M
  C["Generated notices<br/>downloaded"] --> M
  M["Merge near-copies<br/>inside each collection"] --> S{"Split"}
  S -- "80%" --> T["Training"]
  S -- "20%" --> E["Final test"]
  H["Hard cases and<br/>gateway phishing"] --> E
  E -. "near-copies are removed<br/>from the training side" .-> T
  T --> CV["Cross-validation chooses<br/>settings and limit"]
  CV --> F["Model file"]
  E --> R["reports/metrics.json"]
  F --> R
  classDef data fill:#DCFCE7,stroke:#15803D,color:#111827
  classDef work fill:#EDE9FE,stroke:#6D28D9,color:#111827
  classDef out fill:#DBEAFE,stroke:#1D4ED8,color:#111827
  class A,B,C,H data
  class M,S,T,E,CV work
  class F,R out
```

Every download has a fixed version and a checksum. If a file has changed by one letter, the build stops.

## The life of one request

```mermaid
sequenceDiagram
  participant P as Person or program
  participant A as API
  participant M as Model
  participant S as Counters
  P->>A: POST /predict with a message
  A->>A: too large? empty? half a character?
  alt something is wrong
    A-->>P: 413 or 422 with the reason, never with the message
  else the message is fine
    A->>M: how likely is spam?
    M-->>A: probability
    A->>S: count one verdict, without the text
    A->>M: which words decided?
    M-->>A: a score for every word
    A->>A: does an address only look like the sender?
    A-->>P: verdict, probability, limit, words, link warnings
  end
```

## The container

The image is built in three stages: install the packages, train the model, keep only what is needed to
answer. The model is trained inside the image that serves it, so the library versions always match. The
running container has a read-only file system, no special rights and 512 MB of memory, and it is
reachable only from the same computer. See [compose.yaml](../compose.yaml).
