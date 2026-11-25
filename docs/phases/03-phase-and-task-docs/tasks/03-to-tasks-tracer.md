# 03: to-tasks tracer

**What to build:** to-tasks, adapted from Pocock's to-tickets, reads a phase doc and proposes vertical-slice tasks (title, blocked by, what it delivers), using expand-contract for wide refactors. After approval it writes one file per task from the task template, numbered blockers first, every task ready.

**Blocked by:** None (can start immediately)

**Covers:** R6.1, R6.2, R6.3

**Status:** `✅` verified (branch `p03-t03`)

- [x] No task file appears before approval
- [x] Every R-id in the phase is covered by at least one task
- [x] No task blocks on a task that doesn't exist; every status is ready
