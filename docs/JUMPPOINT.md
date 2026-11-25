# budhil-thijm-skills: Jumppoint

Read this first, every session. It points to the rest; read only what the task needs.

_Last updated: 2026-11-25 · hand-written until update-jumppoint exists (phase 02)_

## Next

- **Phase 01: Foundation** — `⬜`, nothing blocks it. Closes R1, R2, R3. See [PLAN.md § 01](PLAN.md#01-foundation).
- **Next action:** build [task 01: plugin and grill-requirements tracer](phases/01-foundation/tasks/01-plugin-tracer.md), the only frontier task. Context: [phases/01-foundation/phase.md](phases/01-foundation/phase.md). implement-phase doesn't exist yet, so build by hand and update status lines by hand.
- **After that:** phases 02 and 03 can run in parallel windows.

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
