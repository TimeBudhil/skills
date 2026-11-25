# 01: tdd skill

**What to build:** The pack's tdd skill, recreated from Pocock's tdd, builds one task red → green → refactor at the seam its phase doc names, testing behaviour, not implementation. It can be called on its own or by implement-phase.

**Blocked by:** None (can start immediately)

**Covers:** R13.1

**Status:** `🔵` built, not verified (branch `p04-t01`)

- [x] On a fixture task, the commit includes a test that fails on the parent commit and passes after
- [x] Tests go through the phase doc's seam, not internal functions
- [ ] Runs with only this plugin enabled

_Unverified:_ "Runs with only this plugin enabled": the fixture run (tests/check-tdd.sh) used --plugin-dir with the pack, but other user plugins stayed installed and enabled in that session, so isolation is unproven. The static check confirms the skill names no outside skill.
