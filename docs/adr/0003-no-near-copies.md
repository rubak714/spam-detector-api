# 0003: No near-copies in the test

**Status:** decided by Claude during development, December 2026. I have not reviewed it yet.

**Problem:** the collections repeat themselves. Many spam messages differ only in a phone number.

**Alternatives**

1. Split at random. Then the model meets old friends in the test and looks better than it is.
2. Remove exact copies only. A new phone number is enough to get past that.
3. Compare the messages without digits, signs and capital letters, and keep one of each.

**Decision:** number 3, before the split. After it, every training message that matches a test message is
removed too, also across the collections.

**Good:** the test measures new messages, not memory.

**Bad:** the test set gets smaller, and the results look worse than in many other projects with the same data.
