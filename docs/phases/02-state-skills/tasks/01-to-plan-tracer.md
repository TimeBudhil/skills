# 01: to-plan tracer

**Stale:** R4.1 changed, see HISTORY entry "2026-12-24: Amended R4.1, R23.1, R23.2, R23.5, R24.1, D53, D55, D64 (R4.1, R23.1, R23.2, R23.5, R24.1, D53, D55, D64)". Reconcile this doc with it, then delete this line.

**What to build:** to-plan reads IDs, titles, Decisions and Open Questions from REQUIREMENTS. It proposes ordered phases (each with its R-ids, the N-ids checked, blockers or 'none', a 'done when' and the reason for its position), waits for approval, then writes PLAN from the template.

**Blocked by:** None (can start immediately)

**Covers:** R4.1, R4.2, N1.3, N1.5

**Status:** `✅` verified (branch `p02-t01-02`)

- [x] On a copy of this repo, the output reproduces the hand-written PLAN's shape
- [x] Every In-Scope R-id is in exactly one phase; PLAN holds no task text
- [x] PLAN is within 150 lines
- [x] The transcript shows no whole-file read of REQUIREMENTS

_Checked:_ headless run on a scratch copy of this repo's docs (PLAN, phases and JUMPPOINT removed): `tests/check-plan.py` PASS (template headings, table columns and field labels match the hand-written PLAN; 80 lines; 8 phases; all 14 capabilities once), `tests/check-no-whole-read.py` PASS (REQUIREMENTS touched only by the skill's grep/sed commands). The phase cut (8 phases) differs from the hand-written 5; the check is shape, not cut.
