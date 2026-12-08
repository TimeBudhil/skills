# skills: Jumppoint

Read this first, every session. It points to the rest; read only what the task needs.

_Last updated: 2026-12-08_

## Next

- **Phase 01: Foundation:** `🔵`, blocked by nothing; built, verification pending, as are 02 (State skills) and 04 (Build). Closes R1, R2, R3. 06 is `✅` and archived; PLAN has no later phase. See [PLAN.md § 01](PLAN.md#01-foundation).
- **Next action:** in this order:
  1. Work out new features: run `grill-requirements` to capture them as R-ids, then `to-plan` for phase 07.
  2. Promote Stretch items: run `stretch`, hand the picks to `amend`, then `to-plan`.
  3. Verify the `🔵` tasks of phases 01 (3 tasks), 02 (1) and 04 (2) so those phases can be archived. Context: [01 phase.md](phases/01-foundation/phase.md), [02 phase.md](phases/02-state-skills/phase.md), [04 phase.md](phases/04-build/phase.md).
  4. Housekeeping: record phase 06's choices without a D-id with `amend` (see HISTORY's phase 06 archive entry), and add `__pycache__/` to `.gitignore`.
- **After that:** nothing is planned; no phase follows 06 yet.

## Open questions

None blocking.

## Read rules

- **Start of a session:** this file, then the phase it names under Next.
- **What to build:** [REQUIREMENTS.md](REQUIREMENTS.md), only the R/N/D ids the phase lists (grep the id). Never the whole file.
- **Order and dependencies:** [PLAN.md](PLAN.md), only the current phase's section.
- **Terms:** [GLOSSARY.md](GLOSSARY.md) when writing phase docs or tasks.
- **Flows:** [flows/INDEX.md](flows/INDEX.md) lists them. Read a flow file only by grepping `docs/flows/` for the phase's R-ids (to-phase-doc does); never whole.
- **The why behind a decision, or anything from the past:** [HISTORY.md](HISTORY.md), by grep only. Never opened by default.

## Update rules

| When this happens | Update |
|---|---|
| A requirement or decision is added or changed | REQUIREMENTS.md (next free id; ids never change), why + old text appended to HISTORY.md |
| A new term appears | GLOSSARY.md |
| Phases or their order change | PLAN.md |
| A task is claimed or finished, or a row is built | Status tags in the task file, REQUIREMENTS.md and PLAN.md |
| A phase is done | Archive it: summary to HISTORY.md, confirmed, then delete its `phases/NN-slug/` folder |
| A session ends | This file's "Next" |

Bump `_Last updated_` in each doc you change.

## The docs

| File | Holds |
|---|---|
| [JUMPPOINT.md](JUMPPOINT.md) | This file: next step, open questions, read/update rules, doc index (≤ 100 lines) |
| [REQUIREMENTS.md](REQUIREMENTS.md) | Summary, In-Scope R, Stretch S, Out-of-Scope X, Non-functional N, Decisions D, Open Questions O |
| [PLAN.md](PLAN.md) | Ordered phases of R-ids with dependencies and status (≤ 150 lines) |
| [GLOSSARY.md](GLOSSARY.md) | Domain terms |
| [flows/INDEX.md](flows/INDEX.md) | One line per flow (F-id, kind, file, purpose), or `_None._` |
| [HISTORY.md](HISTORY.md) | Append-only: decision reasons, superseded text, finished phases |
| `phases/NN-slug/` | One folder per phase: `phase.md` + `tasks/NN-slug.md`. Folders for 01, 02, 04 (`🔵`); 03, 05 and 06 archived |
