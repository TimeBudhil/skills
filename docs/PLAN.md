# skills: Plan

Ordered phases of R-ids from [REQUIREMENTS.md](REQUIREMENTS.md). No task text here; tasks live in `phases/NN-slug/tasks/` (D5). Budget: 150 lines, done phases one line each (D17).

_Last updated: 2026-12-24_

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
| 07 | Tweak, takeaways and agent models | R5.4, R9.5, R9.6, R10.2, R10.3, R11.4, R11.5, R11.6, R23, R24, R25 | N1.1, N2.3, N4.1 | 06 | `🟡` |

**Parallel:** 02 and 03 can run at the same time once 01 is done. 06 runs alone, after 01, 02 and 04. 07 runs alone, after 06.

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

## 07: Tweak, takeaways and agent models

- **Closes:** R5.4 (Behaviours in place of user stories), R9.5 and R9.6 (suggested next steps, the new-window command), R10.2 and R10.3 (show every suggested step, read from a branch), R11.4, R11.5 and R11.6 (queued ideas, new child rows, new capabilities), R23 tweak, R24 get-takeaways, R25 agent models. Also removes the stretch skill (D52) and applies the reworded R2.10, which stays listed under 06.
- **Why here:** it changes skills that 06 and earlier phases built; tweak needs amend's new child rows (R11.5) and the agent model table (R25).
- **Done when:** on a fixture project, tweak makes a small behaviour change through a Sonnet agent and updates its row, and a new window then resumes from an unmerged branch and shows every suggested next step.
- **Phase doc:** [phases/07-tweak-takeaways-and-agent-models/phase.md](phases/07-tweak-takeaways-and-agent-models/phase.md) · [9 tasks](phases/07-tweak-takeaways-and-agent-models/tasks/)

## Not planned

Stretch S1–S5, S7, S9 and S11 wait; each gets a phase once `amend` moves it to In-Scope.
