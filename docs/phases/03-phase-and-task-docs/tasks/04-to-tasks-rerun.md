# 04: to-tasks re-run and comparison

**What to build:** A re-run never touches claimed or done tasks, and new tasks take the next free number. to-tasks ends with the update-jumppoint offer. Run on this repo's phase 04, its output is compared with the hand-written 04 tasks.

**Blocked by:** 01, 03

**Covers:** R6.1 (re-run), R9.2 (offer in to-tasks)

**Status:** `✅` verified (branch `p03-t04`)

- [x] With one task claimed, a re-run leaves it byte-identical
- [x] A run on phase 04 of a copy of this repo covers R7, R13, R14; the differences from the hand-written tasks are reviewed
- [x] The run ends by asking to update JUMPPOINT
