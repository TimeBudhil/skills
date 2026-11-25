---
name: to-tasks
description: Break one phase doc (docs/phases/NN-slug/phase.md) into vertical-slice task files with blocking edges, R-ids, acceptance checklists and a ready status, after the user approves the breakdown. Use when the user wants to turn a phase into tasks, slice a phase, or run to-tasks on a phase number.
---

# To Tasks

_Adapted from Matt Pocock's `to-tickets` skill (MIT, see NOTICE). Kept: tracer-bullet vertical slices, blocking edges, the expand–contract exception for wide refactors, the quiz step, the frontier. Replaced: tracker publishing; the output is one task file per task in the phase's tasks folder._

Break one phase doc into **tasks**: vertical slices, each declaring the tasks that **block** it, written as files only after the user approves the breakdown.

## The docs you read and write

- **Formats:** `${CLAUDE_PLUGIN_ROOT}/templates/TASK.md` owns the task file's fields, their order and exact text, the status line and the checklist rules. `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` owns paths, IDs and status tags. Read both before step 1 and follow them exactly; if they and this file disagree, they win.
- **Input:** the phase number (or `NN-slug`) the user names. If they name none, ask which phase.

## Process

### 1. Gather context

Read, in this order, and nothing more:

- `docs/JUMPPOINT.md`, if it exists, and follow its read rules.
- `docs/phases/NN-slug/phase.md`, whole. Its meta line names the R, N and D ids the phase covers.
- `docs/REQUIREMENTS.md`, **by grep only**, never whole: grep each R and N id the meta line names to get the capability row, its live children (skip `_Retired` rows) and their acceptance criteria; grep each D-id for its line.
- `docs/GLOSSARY.md`, so titles and descriptions use its terms.
- The codebase, enough to know what exists. Look for prefactoring that makes the slices easier: "make the change easy, then make the easy change."

If `docs/phases/NN-slug/tasks/` already holds task files, stop: say that re-running on a phase with tasks isn't supported yet, and write nothing.

Done when you can list every live R and N child the phase covers.

### 2. Draft vertical slices

<vertical-slice-rules>

- Each slice cuts a narrow but COMPLETE path through every layer it touches (schema, API, UI, tests, or whatever layers the project has): vertical, NOT one layer at a time.
- A completed slice is demoable or verifiable on its own (R6.2).
- Each slice fits one fresh context window. A slice whose checklist needs more than about six items is two slices.
- Prefactoring comes first.

</vertical-slice-rules>

Give each slice its **blocking edges**: only the tasks that genuinely gate it. Keep edges minimal so that slices with no shared blockers run in parallel windows.

**Wide refactors are the exception.** A wide refactor is one mechanical change (rename, retype a shared symbol) whose blast radius breaks many call sites at once, so no vertical slice can land green. Sequence it as **expand–contract**: expand (add the new form beside the old), then migrate call sites in batches sized by blast radius, each its own task blocked by the expand, then contract (delete the old form) in a task blocked by every batch.

**Coverage.** Every live R and N child from step 1 is in at least one slice's Covers (R6.1). A slice that delivers only part of a child says which part in brackets. Before step 3, check the union of Covers against your list; add or widen slices until nothing is missing.

**Checklist.** Each slice gets one observable pass/fail check per line. Where an R row's acceptance criterion applies, point at it by id (`R6.1's criterion holds: ...`) rather than copying it.

### 3. Quiz the user

Present the breakdown as a numbered list, in dependency order (blockers first). For each slice show:

- **Title**
- **Blocked by**: slice numbers, or none
- **Covers**: R and N ids
- **What it delivers**: the end-to-end behaviour it makes work

Then ask:

- Does the granularity feel right (too coarse, too fine)?
- Are the blocking edges right: does each slice only wait on slices that genuinely gate it?
- Should any slices be merged or split?

**Write no file in this step** (R6.3). End your turn and wait for the answer. Revise and present again until the user approves the breakdown in so many words.

### 4. Write the task files

Only after approval:

- Create `docs/phases/NN-slug/tasks/` and write one file per approved slice, `NN-slug.md`, numbered from `01` in the approved order. The slug is a short form of the title (two to four words), lowercase, joined by hyphens.
- Each file follows the TASK template's skeleton exactly: the title line, the four fixed fields in order, then the checklist. **Blocked by** names task numbers (`01, 03`) or `None (can start immediately)`; every number it names is a task you wrote, and lower than its own.
- Every status line is `` `⬜` ready ``. You write it once; after that only update-status edits it. Every checklist item is unticked.
- Avoid file paths and code in the task text: they go stale. Exception: a snippet a prototype produced that states a decision more precisely than prose; trim it to the decision and say it came from a prototype.

Done when every approved slice has a file; the union of Covers includes every live R and N child of the phase; every Blocked by number exists and comes first; and every status is ready. Report the files written and the frontier: the tasks with no blockers, which can start now.
