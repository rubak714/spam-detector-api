# Security

This is a learning project for one computer. Please do not open it to the internet without a login and
encryption in front of it.

- **Messages are not stored.** They are not written to a file, a log or an error answer. The dashboard only
  counts verdicts.
- `compose.yaml` publishes the API only on `127.0.0.1`. The container has a read-only file system, no special
  rights, limited memory, and does not run as root.
- The pages show messages as text, never as HTML.
- Downloads have a fixed version and a checksum.
- **The model file can run code when it is loaded**, like every file of this kind. Only load one that you
  trained yourself. That is why there is no model file in this repository.
- `pip-audit` looks for known problems in the packages on every push.

What is missing for real use is in [docs/LIMITATIONS.md](docs/LIMITATIONS.md#what-is-missing-for-real-use).

Found a problem? Please open an issue, without real private messages in it.
