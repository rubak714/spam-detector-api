# Data

Only the first collection is stored in this repository. The others are downloaded to `data/modern/`
by `python -m spam_detector.data`, from a fixed version and checked against a fixed checksum.

<table>
<tr>
<th width="240" align="left">Collection</th>
<th width="360" align="left">Used for</th>
<th width="240" align="left">Licence</th>
</tr>
<tr><td><a href="https://archive.ics.uci.edu/dataset/228/sms+spam+collection">SMS Spam Collection</a>: 5,574 real messages, published in 2011</td><td>Training and test</td><td><a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></td></tr>
<tr><td><a href="https://github.com/reportsmishing/Smishing-Dataset-IMC25">Smishing-Dataset-IMC25</a>: real scam messages reported online, 2017 to 2024</td><td>Training and test</td><td><a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></td></tr>
<tr><td><a href="https://github.com/TelecomsXChangeAPi/OpenTextShield">OpenTextShield</a>: generated legitimate notices, and invented hard cases</td><td>Notices: training and test. Hard cases: test only</td><td>MIT</td></tr>
<tr><td><a href="https://github.com/wspr-ncsu/sms-phishing">NCSU SMS phishing</a>: real phishing texts seen on public SMS gateways</td><td>Test only</td><td>MIT</td></tr>
</table>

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
