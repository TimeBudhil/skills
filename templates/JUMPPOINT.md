# JUMPPOINT.md template

## Rules

- **Path, IDs, status tags and the archive rule:** see `CONVENTIONS.md` in this folder. This template doesn't restate them.
- **Written by:** update-jumppoint, which rewrites the whole file each run. Until it exists, by hand. No other skill edits it (update-status never does); writing skills offer update-jumppoint as their last step.
- **Read by:** every session first, whole, and by gather-jumppoint. It is the read-first file (D7): it points to the rest and holds the read and update rules.
- **Budget:** at most 100 lines (N1.1). Link to other docs instead of copying their content.
- **Headings:** the `##` headings in the skeleton below are fixed. Write them all, in this order, with this exact text. Never add, rename or reorder one.
- **Read rules and Update rules** are generated from `CONVENTIONS.md` and the other templates' Rules headers (who reads what, and how). Don't invent rules here that aren't there.
- **Next** names the lowest-numbered phase not `✅` whose blockers are all `✅`, links its PLAN section and phase doc, and holds the next steps (D23, D48, D60): the Next action is the next step the user wrote or picked (the main step), and Alternatives lists 2–3 other directions, AI-generated suggestions, each step with its exact command. update-jumppoint suggests, the user decides, and a step may be a task, a skill or anything else. When every phase is `✅`, Next says so in place of the phase bullet, and still holds the main step and alternatives.
- **Open questions** lists only the O-ids that block the phase under Next, each linked to REQUIREMENTS. When none do, it says so in one line.
- **The docs** has one row per doc in the standard set, plus one for the phases folder and one for flows/INDEX.md (R21.6). Add the VISUAL-IDENTITY.md row only when it exists in docs/ (R18.3); otherwise leave it out.

## Skeleton

```markdown
# <Project name>: Jumppoint

Read this first, every session. It points to the rest; read only what the task needs.

_Last updated: <YYYY-MM-DD>_

## Next

- **Phase <NN>: <Name>:** `<tag>`, <blocked by nothing / what blocks it>. Closes <R-ids>. See [PLAN.md § <NN>](PLAN.md#<anchor>).
- **Next action:** <the next step the user wrote or picked, linked where it names a file or task>: `<exact command>`. Context: [phases/<NN-slug>/phase.md](phases/<NN-slug>/phase.md).
- **Alternatives (AI-generated suggestions):**
  - <another direction>: `<exact command>`
  - <another direction>: `<exact command>`
- **After that:** <the phase or phases that follow, and which can run in parallel>.

## Open questions

<O-ids that block the phase under Next, one per line with a link, or "None blocking.">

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
| [VISUAL-IDENTITY.md](VISUAL-IDENTITY.md) | Principles, tokens, layout, how it was picked (≤ 60 lines). Only when it exists |
| `phases/NN-slug/` | One folder per phase: `phase.md` + `tasks/NN-slug.md`. <which phases have folders now> |
```
