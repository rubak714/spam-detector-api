# Experiments

Every question here got a script instead of an opinion. All of them use real scam reports that were
used neither for training nor for the final test, so trying things out does not spoil the results.

## Can a scammer disguise the words?

`python experiments/evasion.py` takes 1,000 scams that the model catches, rewrites each one with a
trick and asks again. A person still reads the same message.

| Trick | Before, of 1,000 | Now, of 1,000 |
|---|---|---|
| nothing changed | 1000 | 1000 |
| Cyrillic letters that look the same | 692 | **1000** |
| bold letters | 715 | **1000** |
| invisible characters inside words | 810 | **1000** |
| digits for letters | 950 | 958 |
| dots inside words | 806 | 782 |
| a friendly sentence at the end | 567 | 581 |

**Before**, it was easy: the model looks words up in its vocabulary, and a disguised word is simply
not in there. **Now** every message is first turned into what a person reads: lookalike letters become
normal ones and invisible characters disappear.

**What it cost:** the retrained model catches 6 fewer of the 2,859 reported scams in the final test and
4 fewer of the 1,221 gateway messages.

**What still works for a scammer:** a friendly sentence at the end. The model adds up the words, so
enough nice words outweigh the bad ones. That is a limit of this kind of model.
