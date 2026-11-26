# Conventions

Shared rules for every doc the pack writes. Templates and skills point here and never restate these rules. JUMPPOINT's read and update rules are generated from this file (D7).

## Layout

- Every doc lives in the project's `docs/` folder, with an UPPERCASE name: `docs/JUMPPOINT.md`, `docs/REQUIREMENTS.md`, `docs/PLAN.md`, `docs/GLOSSARY.md`, `docs/HISTORY.md`.
- Each phase has a folder `docs/phases/NN-slug/` holding `phase.md`, and its tasks in `docs/phases/NN-slug/tasks/NN-slug.md`.
- `NN` is two digits. `slug` is lowercase words joined by hyphens.
- Each doc's format is its template in this folder (`templates/<DOC>.md`). A skill writes a doc only from its template.

## IDs

| Prefix | Means | Lives in | Children |
|---|---|---|---|
| `R` | In-Scope capability | REQUIREMENTS | `R1.1`, `R1.2`, …: one testable behaviour each |
| `N` | Non-functional area | REQUIREMENTS | `N1.1`, …: one measurable quality bar each |
| `S` | Stretch item | REQUIREMENTS | none |
| `X` | Out-of-Scope item | REQUIREMENTS | none |
| `D` | Decision | REQUIREMENTS (one line); its why in HISTORY | none |
| `O` | Open question | REQUIREMENTS | none |
| phase `NN` | A phase | PLAN, `docs/phases/NN-slug/` | Matches its PLAN number |
| task `NN` | A task within one phase | `docs/phases/NN-slug/tasks/` | Numbered within its phase |

- **Never renumber, never reuse.** An ID keeps its number for life, even when items around it move or go.
- **Next free ID:** one more than the highest ever used with that prefix (children: within their parent). Count retired IDs too: grep REQUIREMENTS and HISTORY for the prefix.
- **Retiring R, N, S, X or D:** the line or row stays where it is; its text becomes `_Retired YYYY-MM-DD: <reason, or the ID that replaces it>._` and its old text goes to HISTORY. Moving an item between buckets gives it a new ID in the new bucket and retires the old one.
- **Closing an O:** an answered or dropped open question is removed from REQUIREMENTS; its answer (often a new D) goes to HISTORY under the O-id. Its number is never reused.
- References between docs use the bare ID (`R3.2`, `D4`), so a grep for the ID finds every use.

## Status tags

| Tag | Means |
|---|---|
| `⬜` | New: not started. |
| `🟡` | Partial: started, or working but short of the requirement. Add a short note on what's missing. |
| `🔵` | Built, not verified: the work is done but its acceptance check hasn't been run and passed. |
| `✅` | Verified: built, and its acceptance check ran and passed. |

- Every R and N row (capability and child), every task and every phase carries exactly one tag, written in backticks (`` `🔵` ``). S, X, D and O items carry none.
- Every project uses all four tags, including a new project in an empty folder (where everything starts `⬜`).
- **Roll-up** (a capability from its children, a phase from its tasks): `✅` if every child is `✅`; `⬜` if every child is `⬜`; `🔵` if every child is `🔵` or `✅`; otherwise `🟡`.
- **A retired row** keeps the tag it had when it was retired, frozen. Roll-up leaves it out: it is neither set by a task nor counted in its capability.

## HISTORY entries

HISTORY.md is append-only, newest at the bottom. A skill appends without reading the file. Each entry has this shape:

```markdown
## YYYY-MM-DD: <what happened> (<IDs touched>)

- **<ID>:** <what changed>. <why>. Rejected: <alternatives considered>.
- **<ID> old text:** <the text it replaced, when something was replaced>
```

- Every D-id has an entry line that starts with its `**<ID>`, so a grep for the ID finds its why. A revised decision gets a new entry, so the latest why is the last match.
- An entry is never edited after it's written. A later change gets a new entry.

## Archiving a phase

A phase is archived once every one of its tasks is `✅` (update-status reports "phase NN ready to archive"). implement-phase does it at the end of a phase; anyone archiving by hand follows the same steps, in this order:

1. **Write the HISTORY entry.** Append one entry in the shape above, headed `## YYYY-MM-DD: Phase NN <Name> archived (<R-ids closed>)`, with one line each for: the R-ids closed, the D-ids made or applied, notable choices that aren't D-ids, and the branch it was built on.
2. **Confirm it was written.** Grep HISTORY for that heading. If it isn't there, stop: the folder stays.
3. **Then delete the folder** `docs/phases/NN-slug/`, in the same commit as the HISTORY entry.
4. **Collapse PLAN.** Delete the phase's `## NN:` section; its Phases table row, at `✅`, is its one line (D17).

The phase's number is never reused. Anything that pointed into the deleted folder points to the HISTORY entry instead.

## Offer protocol

Every skill that writes docs ends with this step, after its own docs are written and checked. It's the only way a skill other than update-jumppoint touches JUMPPOINT (R9.2, N1.4, N6.2).

1. **Ask.** Ask the user one question: "update JUMPPOINT now?" (with `AskUserQuestion` if it's available, recommended answer yes). Never skip the question and never treat silence or an earlier yes as a yes.
2. **On no:** stop. Don't read, write or touch `docs/JUMPPOINT.md`; it stays unchanged. Say `/update-jumppoint` refreshes it anytime.
3. **On yes:** start one subagent (the Agent tool) with this one-line brief, and do nothing else with JUMPPOINT yourself:

   > Run the update-jumppoint skill on this project's docs/ and reply with exactly one line: the file's line count and the next phase it names, or the error.

4. **Relay.** Show the user the subagent's one-line result as is. Don't read JUMPPOINT afterwards to check it; the subagent did.

## Stale flags

When an ID changes under work already started, the work isn't rewritten; it's flagged. amend writes the flag, through its script, into each started phase doc and each started or claimed task file that references the changed ID.

- **Shape:** one line, after the title (in a phase doc, after its meta line), with a blank line before it:

  ```markdown
  **Stale:** <IDs> changed, see HISTORY entry "<YYYY-MM-DD>: <what happened> (<IDs>)". Reconcile this doc with it, then delete this line.
  ```

- **One line per HISTORY entry.** A second amend adds a second line; the same entry never adds two.
- **Cleared by** the user, or the next implement-phase run, after reconciling the doc with the entry: delete the line. update-status never touches it.
- A flagged doc's other text, and its phase's PLAN row and section, stay as they were.
