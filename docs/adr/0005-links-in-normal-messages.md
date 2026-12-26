# 0005: Friends send links too

**Status:** decided by Claude after an experiment, 26 December 2026. I have not reviewed it yet.

**Problem:** "Here is the recipe", plus a link, was called spam. Only 7 of 3,601 normal messages from 2011
contain a link, so the model had learned that a link means spam.

**Alternatives**

1. Ignore links. A link is one of the best clues, and it would be thrown away for everybody.
2. Collect modern messages between friends. That would be the best answer, but I found no open collection.
3. Add a link to some of the normal training messages.

**Decision:** number 3, for one message in ten. The share was chosen on
[messages outside the final test](../experiments.md#is-a-friends-link-mistaken-for-a-scam).

**Good:** flagged personal messages with a link went from 10.3% to 1.8% in the final test.

**Bad:** phishing from the gateways is caught less often, 89.4% instead of 95.7%. And the added links are
invented. Real people put them in other places, with other words around them.
