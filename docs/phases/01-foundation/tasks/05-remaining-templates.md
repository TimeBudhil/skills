# 05: Remaining templates and the archive rule

**What to build:** Templates exist for JUMPPOINT, PLAN, phase doc and task file, each with a Rules header (who writes, who reads and how, budget, update rules) pointing to the conventions file. The conventions file gains the phase-archive rule (HISTORY summary first, then delete the folder). This repo's hand-written JUMPPOINT, PLAN, phase docs and task files are checked against the templates, and whichever side is wrong is fixed.

**Blocked by:** 02

**Covers:** R2.1 (remaining templates), R2.7, N2.1

**Status:** `✅` verified (branch `p01-t05`)

- [x] All seven doc templates exist in the shared templates folder
- [x] This repo's hand-written docs match their templates' headings, or the mismatch is fixed on one side
- [x] The archive rule states the order: HISTORY entry written and confirmed, then folder deleted
