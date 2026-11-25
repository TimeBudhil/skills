# 03: Task subsets and parallel windows

**What to build:** implement-phase accepts a comma list of task numbers. It skips tasks another window has claimed and says so. A claim whose branch is gone or idle is reported to the user and never taken over.

**Blocked by:** 02

**Covers:** R7.1 (subset), R7.2

**Status:** `⬜` ready

- [ ] `/implement-phase NN 02,04` builds only those tasks
- [ ] Two windows started on the same phase never build the same task
- [ ] A planted stale claim is reported, not taken
