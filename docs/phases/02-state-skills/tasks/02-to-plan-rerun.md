# 02: to-plan re-run keeps started phases

**What to build:** A re-run after a requirements change freezes started and done phases (numbers and contents), only re-cuts unstarted ones, gives new phases the next free number, and collapses done phases to one line.

**Blocked by:** 01

**Covers:** R4.3, N1.5

**Status:** `✅` verified (branch `p02-t01-02`)

- [x] With one phase marked started and a requirement added, a re-run leaves the started phase byte-identical
- [x] The new requirement lands in an unstarted or new phase
- [x] Done phases appear as one line each

_Checked:_ headless re-run on the task 01 output with phase 01 set `✅` (section still present), phase 03 set `🟡` and a new R15 added: `tests/check-plan.py --frozen <before> 03 --has R15` PASS. Phase 03's row and section are byte-identical, 01's row is unchanged and its section was removed, R15 went to new phase 09 (the next free number), and the diff touched only unstarted rows.
