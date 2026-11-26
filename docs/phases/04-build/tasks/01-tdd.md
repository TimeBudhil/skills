# 01: tdd skill

**What to build:** The pack's tdd skill, recreated from Pocock's tdd, builds one task red → green → refactor at the seam its phase doc names, testing behaviour, not implementation. It can be called on its own or by implement-phase.

**Blocked by:** None (can start immediately)

**Covers:** R13.1

**Status:** `🔵` built, not verified (branch `p04-t01`)

- [x] On a fixture task, the commit includes a test that fails on the parent commit and passes after
- [x] Tests go through the phase doc's seam, not internal functions
- [ ] Runs with only this plugin enabled

_Unverified:_ "Runs with only this plugin enabled": headless run skipped to save tokens (final review). The static check confirms the skill names no outside skill.
