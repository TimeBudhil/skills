# 05: Pilot on a copy of japanese-dictionary-services

**What to build:** restructure runs on a scratch copy of japanese-dictionary-services, followed by grill-requirements in gap-fill mode, then the pack's end-to-end checks: the fresh-window test, the traceability grep, and two grill-requirements runs on the same input compared for structure.

**Blocked by:** 02, 04

**Covers:** R12.3, N2.3, N4.1, N5.1

**Status:** `🟡` in progress (branch `phase/05-change-and-migration-t05`)

- [ ] The real repo's git status is clean before and after
- [ ] The copy ends in the standard layout
- [ ] In a fresh window, gather-jumppoint alone names the next phase, its tasks and their R-ids
- [ ] Grepping one R-id finds its row, phase, tasks and status
- [ ] Two grill-requirements runs on the same input produce the same headings and ID scheme
