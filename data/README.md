# Data

Only the first collection is stored in this repository. The others are downloaded to `data/modern/`
by `python -m spam_detector.data`, from a fixed version and checked against a fixed checksum.

| Collection | Used for | Licence |
| --- | --- | --- |
| [SMS Spam Collection](https://archive.ics.uci.edu/dataset/228/sms+spam+collection): 5,574 real messages, published in 2011 | Training and test | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| [Smishing-Dataset-IMC25](https://github.com/reportsmishing/Smishing-Dataset-IMC25): real scam messages reported online, 2017 to 2024 | Training and test | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| [OpenTextShield](https://github.com/TelecomsXChangeAPi/OpenTextShield): generated legitimate notices, and invented hard cases | Notices: training and test. Hard cases: test only | MIT |
| [NCSU SMS phishing](https://github.com/wspr-ncsu/sms-phishing): real phishing texts seen on public SMS gateways | Test only | MIT |

What is changed when the data is loaded:

- **Smishing-Dataset-IMC25:** English messages of 20 characters or more. `<URL>` and
  `<PHONE_NUMBER>` tags become an ordinary link and number, other tags are removed. Messages that
  only deliver a login code, with no link or phone number, are left out, because they are genuine.
- **NCSU SMS phishing:** English messages, one for each distinct first three words, because a few
  campaigns sent thousands of variations.

## Citations

- Almeida, T. & Hidalgo, J. (2011). *SMS Spam Collection* [Dataset]. UCI Machine Learning Repository.
  <https://doi.org/10.24432/C5CC84>
- Agarwal, S., Papasavva, A., Suarez-Tangil, G. & Vasek, M. (2025). *Fishing for Smishing:
  Understanding SMS Phishing Infrastructure and Strategies by Mining Public User Reports*. IMC '25.
  <https://doi.org/10.1145/3730567.3764431>
- Nahapetyan, A., Prasad, S., Childs, K., Oest, A., Ladwig, Y., Kapravelos, A. & Reaves, B. (2024).
  *On SMS Phishing Tactics and Infrastructure*. IEEE Symposium on Security and Privacy.
