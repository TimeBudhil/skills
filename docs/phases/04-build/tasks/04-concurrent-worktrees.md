# 04: Concurrent implementers in worktrees

**What to build:** In a whole-phase run, independent frontier tasks go to background implementer subagents, each in its own worktree branched from the integration branch, briefed with pointers, not copied text. A merger step brings each one back once it has merged the integration tip. Worktrees are cleaned up at the end.

**Blocked by:** 02

**Covers:** R7.3 (branch/worktree flow)

**Status:** `✅` verified (branch `p04-t03-04`)

- [x] On the A/B/C fixture, A and B run concurrently in separate worktrees
- [x] Both merge cleanly into the integration branch
- [x] No worktrees remain after the run
