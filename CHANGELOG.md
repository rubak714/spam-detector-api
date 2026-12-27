# Changelog

## 1.2.0, 27 December 2026

- Added: a link check. It warns about short links and imitated addresses, and never changes the verdict.
- Changed: the README has the same order as my other projects, a page for a 10-year-old and simpler words.
- Changed: the badges are files in this repository, so they always load.

## 1.1.0, 26 December 2026

- Fixed: personal messages with a link were often called spam (10.3%, now 1.8%). The price: phishing from
  the gateways is caught less often (95.7%, now 89.4%).
- Fixed: bold letters, lookalike letters and invisible characters no longer hide a scam.
- Fixed: half a character in a request stopped with an error 500, and error answers repeated the message.
- Fixed: the comparison with the 2011 model showed outdated numbers.
- Added: pages for many messages and a dashboard, a check in the terminal, a game against the model.
- Added: eight experiments, results with their likely range, a quality floor for the model.
- Added: Docker Compose with a locked-down container, and checks from outside.
- Added: decisions, limits, model card, troubleshooting and
  [Rubaiya's Engineering Footprints](docs/FOOTPRINTS.md).

## 1.0.0, 25 December 2026

- First version: a model from the 2011 messages, an API with a score for every word, a demo page, Docker.
- Later on the same day: newer scam reports and notices in the training, and a limit for false alarms.
