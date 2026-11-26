# 06: Review, fix and archive at the end of a phase

**What to build:** When update-status reports the phase ready to archive, implement-phase runs review-phase, fixes the findings in one pass and re-reviews. It then appends the HISTORY summary (R-ids closed, decisions, notable choices, branch), confirms it was written, and deletes the phase folder in the same commit. It ends with the update-jumppoint offer.

**Blocked by:** 04, 05

**Covers:** R7.3 (review), R7.5, N3.2, N6.1

**Status:** `🔵` built, not verified (branch `p04-t06`)

- [x] After a fixture phase finishes, HISTORY has its summary and the folder is gone
- [x] A simulated failure before the HISTORY write leaves the folder in place
- [x] PLAN shows the phase on one line
- [ ] The whole run succeeds with only this plugin enabled

_Unverified:_ "only this plugin enabled": headless run skipped to save tokens (final review); its tdd step depends on 04/01's open plugin-only check.
