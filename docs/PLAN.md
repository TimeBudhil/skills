# budhil-thijm-skills: Plan

Ordered phases of R-ids from [REQUIREMENTS.md](REQUIREMENTS.md). No task text here; tasks live in `phases/NN-slug/tasks/` (D5). Budget: 150 lines, done phases one line each (D17).

_Last updated: 2026-11-25_

_Bootstrap: drafted by hand because to-plan doesn't exist yet. All five phase docs were written by hand on 2026-11-25. Tasks for all five phases were also written by hand. The hand-written 04 phase doc and tasks are comparison fixtures for to-phase-doc and to-tasks (tasks 03/01, 03/04)._

## Phases

| # | Phase | R-ids | N-ids checked here | Blocked by | Status |
|---|---|---|---|---|---|
| 01 | Foundation | R1, R2, R3 | N2.1, N2.2, N3.1 | none | `⬜` |
| 02 | State skills | R4, R8, R9, R10 | N1.1, N1.4, N1.5, N6.2 | 01 | `⬜` |
| 03 | Phase and task docs | R5, R6 | N1.3 | 01 | `⬜` |
| 04 | Build | R7, R13, R14 | N3.2, N6.1 | 02, 03 | `⬜` |
| 05 | Change and migration | R11, R12 | N1.2, N4.1, N5.1, N2.3 | 04 | `⬜` |

**Parallel:** 02 and 03 can run at the same time once 01 is done.

## 01: Foundation

- **Closes:** R1 (plugin manifest, marketplace, README, MIT notice, grill-me recommendation, global grill-requirements removed), R2 (every doc template, layout, ID scheme, status tags, Decisions/Open Questions, HISTORY format, phase archive rule), R3 (grill-requirements moved into the plugin and upgraded to write REQUIREMENTS, GLOSSARY and HISTORY).
- **Why first:** every other skill writes from the R2 templates, and grill-requirements is the main starting point (R3.1).
- **Done when:** the plugin installs, all templates exist, and a grill-requirements run in an empty folder produces the three docs from them.
- **Phase doc:** [phases/01-foundation/phase.md](phases/01-foundation/phase.md) · [7 tasks](phases/01-foundation/tasks/)

## 02: State skills

- **Closes:** R4 to-plan, R8 update-status, R9 update-jumppoint, R10 gather-jumppoint.
- **Why here:** they read and write PLAN, JUMPPOINT and status tags, which P4 and P5 depend on. Once to-plan exists, re-run it on this file to check it reproduces this plan's shape.
- **Done when:** to-plan regenerates this PLAN.md from REQUIREMENTS.md, update-jumppoint writes a JUMPPOINT.md for this repo, and gather-jumppoint resumes from it.
- **Phase doc:** [phases/02-state-skills/phase.md](phases/02-state-skills/phase.md) · [7 tasks](phases/02-state-skills/tasks/)

## 03: Phase and task docs

- **Closes:** R5 to-phase-doc (adapted from Pocock's to-spec), R6 to-tasks (adapted from to-tickets).
- **Why here:** P4 needs the phase.md and task-file formats, and its tasks can be produced by these skills.
- **Done when:** to-phase-doc and to-tasks produce `phases/04-build/` for this repo.
- **Phase doc:** [phases/03-phase-and-task-docs/phase.md](phases/03-phase-and-task-docs/phase.md) · [4 tasks](phases/03-phase-and-task-docs/tasks/)

## 04: Build

- **Closes:** R7 implement-phase (adapted from implement-spec), R13 tdd, R14 review-phase.
- **Why here:** needs task files (P3) and update-status claims (P2).
- **Done when:** implement-phase builds P5's tasks in at least two parallel windows without a collision, and the phase is archived per R2.7.
- **Phase doc:** [phases/04-build/phase.md](phases/04-build/phase.md) · [6 tasks](phases/04-build/tasks/)

## 05: Change and migration

- **Closes:** R11 amend, R12 restructure (including the pilot on a copy of japanese-dictionary-services).
- **Why last:** amend edits phases and tasks (P3, P4 formats); the pilot is the end-to-end check of the whole pack.
- **Done when:** the pilot copy ends in the standard layout, the fresh-window test (N4.1) passes on it, and two grill-requirements runs on the same input match in structure (N2.3).
- **Phase doc:** [phases/05-change-and-migration/phase.md](phases/05-change-and-migration/phase.md) · [5 tasks](phases/05-change-and-migration/tasks/), built by implement-phase

## Not planned

Stretch S1–S11 get a phase only after P5, when they are moved to In-Scope.
