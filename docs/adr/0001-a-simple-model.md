# 0001: A simple model that can explain itself

**Status:** decided by Claude during development, December 2026. I have not reviewed it yet.

**Problem:** which kind of model should read the messages?

**Alternatives**

1. A list of forbidden words. Easy to understand, and easy to get around.
2. A large language model. It probably reads better, but every private message would travel to it or need a
   strong computer, and its reasons could not be checked by adding numbers.
3. Logistic regression on words and word pairs.

**Decision:** number 3.

**Good:** every word has a score, and the scores add up exactly to the verdict. A test checks that. The model
is 0.6 MB and answers in 1.5 ms without a graphics card.

**Bad:** it counts words and does not understand sentences. Enough friendly words outweigh the bad ones, see
[the experiment](../experiments.md#can-a-scammer-disguise-the-words). Number 2 was not measured here, so I
cannot say how much better it would be.
