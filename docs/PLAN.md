# skills: Plan

Ordered phases of R-ids from [REQUIREMENTS.md](REQUIREMENTS.md). No task text here; tasks live in `phases/NN-slug/tasks/` (D5). Budget: 150 lines, done phases one line each (D17).

_Last updated: 2026-12-07_

_Bootstrap: drafted by hand because to-plan doesn't exist yet. All five phase docs were written by hand on 2026-11-25. Tasks for all five phases were also written by hand. The hand-written 04 phase doc and tasks are comparison fixtures for to-phase-doc and to-tasks (tasks 03/01, 03/04)._

## Phases

| # | Phase | R-ids | N-ids checked here | Blocked by | Status |
|---|---|---|---|---|---|
| 01 | Foundation | R1, R2, R3 | N2.1, N2.2, N3.1 | none | `🔵` |
| 02 | State skills | R4, R8, R9, R10 | N1.1, N1.4, N1.5, N6.2 | 01 | `🔵` |
| 03 | Phase and task docs | R5, R6 | N1.3 | 01 | `✅` |
| 04 | Build | R7, R13, R14 | N3.2, N6.1 | 02, 03 | `🔵` |
| 05 | Change and migration | R11, R12 | N1.2, N4.1, N5.1, N2.1 | 04 | `✅` |
| 06 | Skill refinements and new skills | R2.8–R2.10, R3.5, R4.4, R7.6–R7.9, R9.4, R15, R16, R17, R18, R19, R20, R21, R22 | N1.6, N6.3, N6.4, N6.5 | 01, 02, 04 | `✅` |

**Parallel:** 02 and 03 can run at the same time once 01 is done. 06 runs alone, after 01, 02 and 04.

## 01: Foundation

- **Closes:** R1 (plugin manifest, marketplace, README, MIT notice, grill-me recommendation, global grill-requirements removed), R2 (every doc template, layout, ID scheme, status tags, Decisions/Open Questions, HISTORY format, phase archive rule), R3 (grill-requirements moved into the plugin and upgraded to write REQUIREMENTS, GLOSSARY and HISTORY).
- **Why here:** every other skill writes from the R2 templates, and grill-requirements is the main starting point (R3.1).
- **Done when:** the plugin installs, all templates exist, and a grill-requirements run in an empty folder produces the three docs from them.
- **Phase doc:** [phases/01-foundation/phase.md](phases/01-foundation/phase.md) · [7 tasks](phases/01-foundation/tasks/)

## 02: State skills

- **Closes:** R4 to-plan, R8 update-status, R9 update-jumppoint, R10 gather-jumppoint.
- **Why here:** they read and write PLAN, JUMPPOINT and status tags, which P4 and P5 depend on. Once to-plan exists, re-run it on this file to check it reproduces this plan's shape.
- **Done when:** to-plan regenerates this PLAN.md from REQUIREMENTS.md, update-jumppoint writes a JUMPPOINT.md for this repo, and gather-jumppoint resumes from it.
- **Phase doc:** [phases/02-state-skills/phase.md](phases/02-state-skills/phase.md) · [7 tasks](phases/02-state-skills/tasks/)

## 04: Build

- **Closes:** R7 implement-phase (adapted from implement-spec), R13 tdd, R14 review-phase.
- **Why here:** needs task files (P3) and update-status claims (P2).
- **Done when:** implement-phase builds P5's tasks in at least two parallel windows without a collision, and the phase is archived per R2.7.
- **Phase doc:** [phases/04-build/phase.md](phases/04-build/phase.md) · [6 tasks](phases/04-build/tasks/)

## 06: Skill refinements and new skills

- **Closes:** R2.8–R2.10 (F prefix, CONVENTIONS § Dev flow, new-window warning), R3.5 (merge-mode question), R4.4 (one phase or several?), R7.6–R7.9 (JUMPPOINT on the phase branch, merge modes, unmerged-blocker question, parallel phase branches), R9.4 (proposed next step), R15 stretch, R16 prototype, R17 wireframe, R18 VISUAL-IDENTITY, R19 merge-docs, R20 huh, R21 to-flows and flow docs, R22 attribution check.
- **Why here:** changes skills built in 01, 02 and 04; their new rows sit here because frozen phases take no new rows. One phase by the user's choice (D31). R22.2 waits on O7.
- **Done when:** on a throwaway test project, grill-requirements records a merge mode and writes `docs/flows/` through to-flows, to-plan asks one phase or several, implement-phase ends with JUMPPOINT committed on the phase branch, stretch, prototype, wireframe, merge-docs and huh each leave their documented output, and the pre-push hook strips a Claude trailer from an unpushed commit.
- **Phase doc:** [phases/06-skill-refinements-and-new-skills/phase.md](phases/06-skill-refinements-and-new-skills/phase.md) · [17 tasks](phases/06-skill-refinements-and-new-skills/tasks/)

## Not planned

Stretch S1–S5, S7, S8, S9 and S11 wait; each gets a phase once `amend` (or `stretch`) moves it to In-Scope.
