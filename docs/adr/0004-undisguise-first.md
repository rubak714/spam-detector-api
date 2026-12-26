# 0004: Read a message like a person first

**Status:** decided by Claude during development, December 2026. I have not reviewed it yet.

**Problem:** a scammer can write "раrсеl" with Cyrillic letters. A person sees no difference, the model sees
an unknown word. In an [experiment](../experiments.md#can-a-scammer-disguise-the-words) three such tricks let
19% to 31% of the caught scams through.

**Alternatives**

1. Add disguised messages to the training data. There are endless variations.
2. Flag every message with unusual letters. That punishes everybody who writes in another alphabet.
3. Turn lookalike, bold and invisible characters back into plain ones before reading.

**Decision:** number 3. Every plain letter remembers its place in the original, so the page still marks the
right words.

**Good:** all three tricks stopped working, 1,000 of 1,000 are caught.

**Bad:** a real Russian or Greek text turns into a strange mixture. This model only knows English anyway.
