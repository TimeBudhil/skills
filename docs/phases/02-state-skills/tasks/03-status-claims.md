# 03: update-status task status and claims

**What to build:** update-status moves a task's status line through ready → in progress (with branch name, as the claim) → 🔵 → ✅. A second claim on an in-progress task is refused. It can also be run by hand to fix a mark.

**Blocked by:** None (can start immediately)

**Covers:** R8.1

**Status:** `✅` verified (branch `p02-t03-04`)

- [x] Claiming a ready task writes 'in progress' and the branch name
- [x] A second claim on the same task is refused with the holder's branch
- [x] A manual run can set any status on a fixture task
