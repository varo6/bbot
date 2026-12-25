# Changelog

All notable changes to bbot are documented in this file.

## 0.1.0

Initial release of bbot.

- Pure per-chat turn state machine with exhaustive `verify` safety and liveness proofs.
- Semantic version parsing, GitHub release metadata decoding, and `SHA256SUMS` verification.
- Self-update (`bbot update`) and rollback (`bbot rollback`) with checksum, version verification, and atomic binary swap.
- POSIX installer (`install.sh`) and systemd user unit (`bbot.service`).
