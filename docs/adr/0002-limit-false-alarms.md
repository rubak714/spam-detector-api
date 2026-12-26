# 0002: The limit protects normal messages

**Status:** decided by Claude during development, December 2026. I have not reviewed it yet.

**Problem:** from which probability on is a message called spam?

**Alternatives**

1. 50%. It is the usual value, and it treats both mistakes as equally bad.
2. The value with the best F1 score. It depends on how much spam happens to be in the training data.
3. The lowest value that flags at most 5 of 1,000 normal messages.

**Decision:** number 3, for each collection of normal messages separately, and never below 50%.

**Good:** a lost message from the bank is worse than one more scam in the inbox, and the rule says so openly.

**Bad:** it costs caught spam. With 50 false alarms in 1,000 the model would catch about 97% of the modern
scams instead of 89%, see [the price list](../experiments.md#what-do-fewer-false-alarms-cost).

The 50% floor came later. When the collections were separated very cleanly, the rule alone chose a limit of
0.6%, and a message that was almost certainly normal would have been called spam.
