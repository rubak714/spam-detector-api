# Technical decisions

Each record explains one choice: the problem, the alternatives, the reason and the price.

| Record | Decision | The price |
|---|---|---|
| [0001](adr/0001-a-simple-model.md) | A simple model that can explain itself | it counts words, it does not understand sentences |
| [0002](adr/0002-limit-false-alarms.md) | The limit protects normal messages | some scams get through |
| [0003](adr/0003-no-near-copies.md) | No near-copies in the test | a smaller test and less impressive numbers |
| [0004](adr/0004-undisguise-first.md) | Read a message like a person first | other alphabets become a mixture |
| [0005](adr/0005-links-in-normal-messages.md) | Friends send links too | fewer scams are caught |
| [0006](adr/0006-link-check-beside-the-verdict.md) | The link check gives a hint, not a verdict | it sees only one in ten real phishing links |

I chose the project and asked for more than its basic version. Claude made these six decisions while building
it. I have not reviewed them yet, see [AI assistance](AI_ASSISTANCE.md).
