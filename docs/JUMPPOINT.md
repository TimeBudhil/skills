# budhil-thijm-skills: Jumppoint

Read this first, every session. It points to the rest; read only what the task needs.

_Last updated: 2026-11-26_

## Next

- **Phase 01: Foundation:** `🔵`, blocked by nothing. Closes R1, R2, R3. See [PLAN.md § 01](PLAN.md#01-foundation). Every phase is built on branch `build/all-phases` (never `main`). 03 and 05 are `✅` and archived; 02 and 04 are `🔵`.
- **Next action:** no frontier tasks; four `🔵` tasks wait on checks. [01/01](phases/01-foundation/tasks/01-plugin-tracer.md) and [01/07](phases/01-foundation/tasks/07-cut-over.md) need a plugin-only empty-folder run (`claude -p --setting-sources project --plugin-dir <pack>`); [01/03](phases/01-foundation/tasks/03-history-and-glossary.md) needs an update run with the HISTORY append allowed. [01/06](phases/01-foundation/tasks/06-readme-and-notice.md) needs the user's decision: D1's name `budhil-thijm-skills` contains the author's name, which N3.1 forbids. Then mark them with `update-status`. Context: [phases/01-foundation/phase.md](phases/01-foundation/phase.md).
- **After that:** phase 02 `🔵` ([task 06](phases/02-state-skills/tasks/06-offer-protocol.md) needs an interactive run to see the offer prompt) and phase 04 `🔵` ([01](phases/04-build/tasks/01-tdd.md) and [06](phases/04-build/tasks/06-review-and-archive.md) need plugin-only runs). Archive each phase once it is `✅`. N2.3 (the user reviews each drafted skill) is `⬜`. Then the user merges `build/all-phases` into `main`.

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
| `phases/NN-slug/` | One folder per phase: `phase.md` + `tasks/NN-slug.md`. 01, 02 and 04 remain (all `🔵`); 03 and 05 archived |
