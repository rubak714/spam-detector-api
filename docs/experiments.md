# Experiments

Every question here got a script instead of an opinion. All of them use real scam reports that were
used neither for training nor for the final test, so trying things out does not spoil the results.

## Can a scammer disguise the words?

`python experiments/evasion.py` takes 1,000 scams that the model catches, rewrites each one with a
trick and asks again. A person still reads the same message.

| Trick | Still caught, of 1,000 |
|---|---|
| nothing changed | 1000 |
| Cyrillic letters that look the same | 692 |
| bold letters | 715 |
| invisible characters inside words | 810 |
| digits for letters | 950 |
| dots inside words | 806 |
| a friendly sentence at the end | 567 |

The answer is yes, and it is easy. The model looks words up in its vocabulary, and a disguised word is
simply not in there.
