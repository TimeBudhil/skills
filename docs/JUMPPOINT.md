# skills: Jumppoint

Read this first, every session. It points to the rest; read only what the task needs.

_Last updated: 2026-12-24_

## Next

- **Every phase in PLAN is built:** 03, 05, 06 and 07 are `✅`; 01, 02 and 04 are `🔵` (built, not verified).
- **Next action:** None. The user's words: "I will continue to test and manage on real projects, and I will come back and update statuses accordingly."
- **Alternatives (AI-generated suggestions):** None, by the user's choice.
- **Still `🔵`:** [phase 01](PLAN.md#01-foundation) tasks 01, 03 and 07 ([doc](phases/01-foundation/phase.md)); [phase 02](PLAN.md#02-state-skills) task 06 ([doc](phases/02-state-skills/phase.md)); [phase 04](PLAN.md#04-build) tasks 01 and 06 ([doc](phases/04-build/phase.md)).
- **Rows still `🔵`:** R1.1, R1.4, R2.1, R2.2, R2.5, R2.6, R3.1, R3.3, R4.1, R7.3, R7.5, R9.2, R13.1, N1.4, N3.2, N6.1, N6.2.
- **Still `🟡`:** N2.3 (only the tweak and get-takeaways reviews are on record).
- **Stale flags:** phase 02's `phase.md` and task 01 are flagged for the amended R4.1.
- **After that:** PLAN has no phase after 07.

## Open questions

None blocking.

## Read rules

- **Start of a session:** this file, then the phase it names under Next.
- **What to build:** [REQUIREMENTS.md](REQUIREMENTS.md), only the R/N/D ids the phase lists (grep the id). Never the whole file.
- **Flows:** [flows/INDEX.md](flows/INDEX.md) lists them. Read a flow file only by grepping `docs/flows/` for the phase's R-ids (to-phase-doc does); never whole.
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
| [HISTORY.md](HISTORY.md) | Append-only: decision reasons, superseded text, finished phases |
| [flows/INDEX.md](flows/INDEX.md) | One line per flow (F-id, kind, file, purpose), or `_None._`; flows in `flows/<kind>-<slug>.md` |
| `phases/NN-slug/` | One folder per phase: `phase.md` + `tasks/NN-slug.md`. Folders for 01, 02 and 04 (`🔵`); 03, 05, 06 and 07 archived |
