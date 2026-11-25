# 02: Shared conventions and decisions in REQUIREMENTS

**What to build:** A shared conventions file defines the ID scheme, the status tags ⬜ 🟡 🔵 ✅, the `docs/` layout and the HISTORY entry shape. The REQUIREMENTS template gains Decisions (D) and Open Questions (O) sections and uses the four tags on every project. grill-requirements records decisions from the interview as D-ids and keeps all its current interview rules.

**Blocked by:** 01

**Covers:** R2.3, R2.4, R2.5 (D/O sections), R3.4

**Status:** `✅` verified (branch `p01-t01-02`)

- [x] The conventions file exists and the REQUIREMENTS template points to it, not restating it
- [x] A fixture interview that makes an architecture choice produces a D-id in Decisions
- [x] Every In-Scope and Non-functional child in the output has an acceptance criterion
- [x] Rows carry exactly one of the four tags, with 🔵 defined as built but not verified
