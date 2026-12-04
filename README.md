# DM32 Frankenfirmware
Experimental Baofeng DM-32UV integration. Priorities: expanded contacts and channels, multimode operation and unified CPS.

## Development
Run `git submodule update --init` to retrieve four pinned upstream snapshots. Run `make test` for scaffold host tests and `python3 tools/audit_limits.py` for source audit. See docs/upstream-audit.md and docs/storage.md. Upstream sources retain their respective licenses; GPL integration requires compatible distribution terms.

**Not flashable.** Hardware build remains disabled until a verified flash layout, working baseline build and migration tests exist. Do not flash this scaffold.
