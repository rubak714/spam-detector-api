# How this was built (the honest version)

I would rather you hear this from me than guess it: **Claude, an AI assistant by Anthropic, wrote
the code, tests and documentation in this repository**, including the first draft of this page.

## What I did

- **Chose the project.** It is one of seven from a list of weekend coding projects.
- **Set the direction.** I asked for a version that goes further than the list, picked the coding
  guidelines it had to follow, and asked for the README to say plainly who did what.
- **Own the repository.** I am responsible for what is in it.

## What Claude did

- Wrote the training code, the API, the demo page, the tests, the Dockerfile and the CI setup.
- Decided how to go beyond the basic version: a score for every word, merging near-identical
  messages before the split, choosing the threshold for few false alarms, and a batch endpoint.
- Trained the model and ran the tests and the container. Every number in the README comes from those
  runs, on 25 December 2026.

## What changed along the way

- **Word pairs were built, then removed.** They scored no better than single words in
  cross-validation (0.9822 against 0.9825 average precision), so the extra code had to go.
- **The first word scores were wrong.** They did not add up to the model's own output when the model
  split words differently from the explanation code. A test caught it, and both now use the same
  tokenizer.
- **Trying modern messages showed the limits.** A verification code was flagged as spam and a parcel
  scam got through. Both are in the README instead of hidden.

## What would make it better

- [ ] Recent messages in the training data, including verification codes and parcel scams
- [ ] A larger test set, because 120 spam messages leave recall uncertain
