# 02: amend propagation

**What to build:** After the edit, amend greps the ID across PLAN and phase folders and lists everything affected. It updates unstarted phases and tasks, and adds a stale flag (naming the ID and the HISTORY entry) to started or claimed ones. It applies to-plan's coverage rule when R-ids were added or removed, adds new terms to GLOSSARY, handles bucket moves (new ID, old ID retired with a pointer), and ends with the update-jumppoint offer.

**Blocked by:** 01

**Covers:** R11.3

**Status:** `🟡` in progress (branch `phase/05-change-and-migration-t02`)

- [x] On a fixture with one started and one unstarted phase, the unstarted one is updated and the started one is flagged
- [x] No In-Scope R-id ends up in zero or two phases
- [x] A Stretch-to-In-Scope move gives a new R-id and retires the S-id with a pointer

_Checked:_ `python3 -m unittest tests/test_amend.py` (55 tests) passes. Headless `/budhil-thijm-skills:amend` runs (plugin only) on scratch copies of this repo's docs with phase 01 reset to unstarted and phase 05 started, each checked with `tests/check-amend-propagation.py`, all PASS: amending D19 reworded phase 01's story 5 and put one stale flag (naming D19 and the 2026-11-25 entry) on phase 05's phase.md, which changed by nothing else; moving S4 to In-Scope gave R15 (R15.1), retired S4 as "moved to R15", put R15 in unstarted phase 01 only, updated PLAN's Not planned line and flagged the claimed task 02/02; `coverage: ok` after each run; no run read REQUIREMENTS or HISTORY whole.
