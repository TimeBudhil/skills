# 05: Pilot on a copy of japanese-dictionary-services

**What to build:** restructure runs on a scratch copy of japanese-dictionary-services, followed by grill-requirements in gap-fill mode, then the pack's end-to-end checks: the fresh-window test, the traceability grep, and two grill-requirements runs on the same input compared for structure.

**Blocked by:** 02, 04

**Covers:** R12.3, N2.3, N4.1, N5.1

**Status:** `🟡` in progress (branch `phase/05-change-and-migration-t05`)

- [x] The real repo's git status is clean before and after
- [x] The copy ends in the standard layout
- [x] In a fresh window, gather-jumppoint alone names the next phase, its tasks and their R-ids
- [x] Grepping one R-id finds its row, phase, tasks and status
- [x] Two grill-requirements runs on the same input produce the same headings and ID scheme

_Checked:_ on a scratch copy of japanese-dictionary-services (`tests/run-pilot.sh`, only this plugin loaded). Real repo `## main...origin/main`, HEAD 54ab51c, clean before and after. restructure placed or archived all 62 source sections, 60 decision rows became D-ids, the 10 glossary terms went to GLOSSARY, and the active spec became phase 01 (`tests/check-restructure.py` OK; `inventory.py --layout` says `standard` after every step; `tests/check-jumppoint.py` passes). Then grill-requirements ran in gap-fill mode, and one extra to-tasks run gave phase 01 its 8 tasks, because restructure leaves tasks to to-tasks. In a fresh window, gather-jumppoint named phase 01, all 8 open tasks and their R-ids, and read only JUMPPOINT plus greps of the task files and the REQUIREMENTS rows (`tests/check-gather-jumppoint.py` ALL PASS). `tests/check-pilot.py trace` on R3.2 found its row (`🔵`), PLAN, phase.md and tasks 05 and 08. `check-pilot.py compare` on two gap-fill runs from the same post-restructure copy found the same 6 docs, the same headings and the same ID scheme; only the IDs added differ. That run-consistency check is N2.1 in REQUIREMENTS, though this task's Covers line says N2.3.
