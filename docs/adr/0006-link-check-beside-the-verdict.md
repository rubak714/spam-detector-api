# 0006: The link check gives a hint, not a verdict

**Status:** decided by Claude after an experiment, 27 December 2026. I have not reviewed it yet.

**Problem:** the model sees that there is a link, but it cannot see that `royalmail-redelivery.co` is not Royal
Mail.

**Alternatives**

1. Open every link and look. That tells the scammer that somebody has read the message.
2. Ask an online service about every address. Then a stranger learns who gets which messages.
3. Keep a list of the real addresses of all companies. It is never complete, and somebody has to care for it.
4. Compare the address with the words of the message, on this computer.

**Decision:** number 4. The result stands beside the verdict and does not change it.

**Good:** no list of companies, no internet, and an explanation that everybody understands. Only 6 of 586
genuine notices got a warning in [the experiment](../experiments.md#can-the-address-give-a-scam-away).

**Bad:** it helps only with one in ten real phishing texts, because many scammers use an address without any
known name. No warning does not mean that a link is safe.
