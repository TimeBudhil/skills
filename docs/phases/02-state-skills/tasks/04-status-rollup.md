# 04: update-status roll-up to requirements and PLAN

**What to build:** After any task change, update-status recomputes the tag of every R/N row the task covers (the minimum over all tasks naming it), flips the phase in PLAN to done only when every task is ✅, and then reports 'phase NN ready to archive'. It never edits JUMPPOINT.

**Blocked by:** 03

**Covers:** R8.2, R8.3, R8.4

**Status:** `⬜` ready

- [ ] Finishing the last task covering an R row sets the row's tag; earlier tasks don't
- [ ] The phase flips only on the last ✅ and the report line appears
- [ ] JUMPPOINT is byte-identical before and after every update-status run
