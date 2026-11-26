# 02: amend propagation

**What to build:** After the edit, amend greps the ID across PLAN and phase folders and lists everything affected. It updates unstarted phases and tasks, and adds a stale flag (naming the ID and the HISTORY entry) to started or claimed ones. It applies to-plan's coverage rule when R-ids were added or removed, adds new terms to GLOSSARY, handles bucket moves (new ID, old ID retired with a pointer), and ends with the update-jumppoint offer.

**Blocked by:** 01

**Covers:** R11.3

**Status:** `🟡` in progress (branch `phase/05-change-and-migration-t02`)

- [ ] On a fixture with one started and one unstarted phase, the unstarted one is updated and the started one is flagged
- [ ] No In-Scope R-id ends up in zero or two phases
- [ ] A Stretch-to-In-Scope move gives a new R-id and retires the S-id with a pointer
