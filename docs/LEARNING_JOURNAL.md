# Learning journal

This page is for my own runs and my own words. An entry appears only after I have done the exercise on my own
computer, with its date. No AI assistant may write one. **There is no entry yet.**

## Exercises

Each one takes 5 to 20 minutes and has something to find out.

| # | Exercise | Command | What I want to be able to explain |
|---|---|---|---|
| 1 | Start the project and check three messages from my head | `docker compose up -d --build --wait` | what the red and teal words mean |
| 2 | Add up the word scores of one message by hand | `python -m spam_detector.check "..."` | how a sum becomes a probability |
| 3 | Play one round against the model | `python scripts/quiz.py --round 3` | which clue I used and the model did not |
| 4 | Write a scam that the model lets through | the page at <http://localhost:8000> | why it did not notice |
| 5 | Write a harmless message that it flags | the same page | which word is to blame, and where it learned that |
| 6 | Allow 20 false alarms in 1,000 instead of 5, and train again | `MAX_FALSE_ALARM_RATE` in `train.py` | what I win and what I lose |
| 7 | Break one test on purpose and read its message | `pytest` | what this test protects |
| 8 | Repeat one experiment and compare the numbers | `python experiments/friendly_links.py` | whether I would have decided the same |

## Questions for later

- Which of the [five decisions](TECHNICAL_DECISIONS.md) would I make differently?
- Which of my assumptions turned out to be wrong?
- What can I now explain without looking it up?
