# budhil-thijm-skills: Jumppoint

Read this first, every session. It points to the rest; read only what the task needs.

_Last updated: 2026-11-25 · hand-written until update-jumppoint exists (phase 02)_

## Next

- **Build state:** all work is on branch `build/all-phases` (never `main`). Paused mid-run on 2026-11-25. Shared build notes for implementers were in the session scratchpad and may be gone; the rules are in each phase doc and `templates/`.
- **Done (merged):** phase 01 tasks 01–07 (01, 03, 06 `🔵`, rest `✅`); phase 02 tasks 01–07 (06 `🔵`); phase 03 task 03; phase 04 tasks 01 (`🔵`) and 05. Status lines in each task file are current.
- **In flight when paused:** phase 03 tasks 01–02 (branch `p03-t01-02`) and phase 04 task 02 (branch `p04-t02`). Merge them into `build/all-phases` if they finished, otherwise rebuild.
- **Next action:** remaining frontier: [phase 03 task 04](phases/03-phase-and-task-docs/tasks/04-to-tasks-rerun.md) (after 03/01), then phase 04 tasks 03, 04, 06, then all of phase 05. Then review the branch with `review-phase`, roll up status with `skills/update-status`, archive done phases, and run `update-jumppoint`.
- **Open conflict:** D1's plugin name `budhil-thijm-skills` contains the author's name; N3.1 forbids personal names. Needs the user's call (rename vs amend N3.1).

## Open questions

None open. New ones go to [REQUIREMENTS.md § Open Questions](REQUIREMENTS.md#open-questions) as `O<n>`.

## Read rules

- **Start of a session:** this file, then the phase it names under Next.
- **What to build:** [REQUIREMENTS.md](REQUIREMENTS.md), only the R/N/D ids the phase lists (grep the id). Never the whole file.
- **Order and dependencies:** [PLAN.md](PLAN.md), only the current phase's section.
- **Terms:** [GLOSSARY.md](GLOSSARY.md) when writing phase docs or tasks.
- **The why behind a decision, or anything from the past:** [HISTORY.md](HISTORY.md), by grep only. Never opened by default.

## Update rules

| When this happens | Update |
|---|---|
| A requirement or decision is added or changed | REQUIREMENTS.md (next free id; ids never change), why + old text appended to HISTORY.md |
| A new term appears | GLOSSARY.md |
| Phases or their order change | PLAN.md |
| A task is claimed or finished, or a row is built | Status tags in the task file, REQUIREMENTS.md and PLAN.md |
| A phase is done | Summary to HISTORY.md, then delete its `phases/NN-slug/` folder |
| A session ends | This file's "Next" |

Bump `_Last updated_` in each doc you change.

## The docs

| File | Holds |
|---|---|
| [JUMPPOINT.md](JUMPPOINT.md) | This file: next step, open questions, read/update rules, doc index (≤ 100 lines) |
| [REQUIREMENTS.md](REQUIREMENTS.md) | Summary, In-Scope R, Stretch S, Out-of-Scope X, Non-functional N, Decisions D, Open Questions O |
| [PLAN.md](PLAN.md) | Ordered phases of R-ids with dependencies and status (≤ 150 lines) |
| [GLOSSARY.md](GLOSSARY.md) | Domain terms |
| [HISTORY.md](HISTORY.md) | Append-only: decision reasons, superseded text, finished phases |
| `phases/NN-slug/` | One folder per phase: `phase.md` + `tasks/NN-slug.md`. Phase docs and tasks for 01–05 written, all ready |
