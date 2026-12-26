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
- Found the newer data and added it when I asked for the work to continue.
- Trained the model and ran the tests and the container. Every number in the README comes from those
  runs, on 25 and 26 December 2026.

## What changed along the way

- **Word pairs were built, removed, then brought back.** On the 2011 messages they scored no better
  than single words (0.9822 against 0.9825 average precision), so they were taken out. With the newer
  messages they do help (0.9965 against 0.9926), so they returned.
- **The first word scores were wrong.** They did not add up to the model's own output when the model
  split words differently from the explanation code. A test caught it, and both now use the same
  tokenizer.
- **The first version failed on modern messages.** A verification code was flagged as spam and a
  parcel scam got through. Measured properly, it caught fewer than half of the modern scams and flagged
  about 1 in 3 legitimate notices.
- **Newer data did not fix the codes at first.** "Your verification code is 482913" was still flagged,
  because people had reported genuine login codes as scams. Leaving those reports out fixed it.

## What would make it better

- [ ] Real modern normal messages, if an openly licensed collection appears
- [ ] Comparing a link with the company the message claims to be from
