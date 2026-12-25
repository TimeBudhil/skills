---
name: to-tasks
description: Break one phase doc (docs/phases/NN-slug/phase.md) into vertical-slice task files with blocking edges, R-ids, acceptance checklists and a ready status, after the user approves the breakdown. Use when the user wants to turn a phase into tasks, slice a phase, or run to-tasks on a phase number.
---

# To Tasks

_Adapted from Matt Pocock's `to-tickets` skill (MIT; see README § NOTICE and LICENSE). Kept: tracer-bullet vertical slices, blocking edges, the expand–contract exception for wide refactors, the quiz step, the frontier. Replaced: tracker publishing; the output is one task file per task in the phase's tasks folder._

Break one phase doc into **tasks**: vertical slices, each declaring the tasks that **block** it, written as files only after the user approves the breakdown.

## The docs you read and write

- **Formats:** `${CLAUDE_PLUGIN_ROOT}/templates/TASK.md` owns the task file's fields, their order and exact text, the status line and the checklist rules. `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` owns paths, IDs and status tags. Read both before step 1 and follow them exactly; if they and this file disagree, they win.
- **Input:** the phase number (or `NN-slug`) the user names. If they name none, ask which phase.

**Free-text answers:** when the user answers a question with `/huh`, `/wait-what` or `?`, follow `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Free-text answers.

## Process

### 1. Gather context

Read, in this order, and nothing more:

- `docs/JUMPPOINT.md`, if it exists, and follow its read rules.
- `docs/phases/NN-slug/phase.md`, whole. Its meta line names the R, N and D ids the phase covers.
- `docs/REQUIREMENTS.md`, **by grep only**, never whole: grep each R and N id the meta line names to get the capability row, its live children (skip `_Retired` rows) and their acceptance criteria; grep each D-id for its line.
- `docs/GLOSSARY.md`, so titles and descriptions use its terms.
- The codebase, enough to know what exists. Look for prefactoring that makes the slices easier: "make the change easy, then make the easy change."

**Re-run.** If `docs/phases/NN-slug/tasks/` already holds task files, this is a re-run. Grep each file's `**Status:**` and `**Covers:**` lines (read a file whole only if you need its scope):

- A task whose status is not ready (`🟡`, `🔵`, `✅`) is **locked**: claimed or finished. Never edit, rename, renumber or delete it.
- A ready task (`⬜`) is kept as it is unless the user asks in step 3 to change it.
- The gap is every live R and N child, or bracketed part, that no existing task covers. New slices cover the gap, and may be blocked by existing tasks.
- If the gap is empty and the user asked for nothing new, say so and write nothing.

Done when you can list every live R and N child the phase covers and, on a re-run, which of them existing tasks already cover.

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

**Checklist.** Each slice gets one observable pass/fail check per line. Where an R row's acceptance criterion applies, point at it by id (`R6.1's criterion holds: ...`) rather than copying it. Take the edge cases from the phase doc's Behaviours section: each line becomes, or is part of, a check in a slice that covers its R-id.

Done when every slice has a title, its blocking edges, its Covers and a checklist, and the union of Covers includes every live R and N child from step 1.

### 3. Quiz the user

Present the breakdown under the line `AI-generated suggestion:`, as a numbered list, in dependency order (blockers first). On a re-run, first list the existing tasks by number with their status (locked or ready) and Covers, then number the new slices from the next free number: one above the highest existing task number. For each new slice show:

- **Title**
- **Blocked by**: slice numbers, or none
- **Covers**: R and N ids
- **What it delivers**: the end-to-end behaviour it makes work

Then ask:

- Does the granularity feel right (too coarse, too fine)?
- Are the blocking edges right: does each slice only wait on slices that genuinely gate it?
- Should any slices be merged or split?

**Write no file in this step** (R6.3). End your turn and wait for the answer. Revise and present again until the user approves the breakdown in so many words. Done when the user has approved the breakdown and no file has been written.

### 4. Write the task files

Only after approval:

- Create `docs/phases/NN-slug/tasks/` and write one file per approved slice, `NN-slug.md`, numbered from `01` in the approved order. On a re-run, number from the next free number instead, and leave every existing file byte-identical unless the user asked to change a ready one; a locked task is never written. The slug is a short form of the title (two to four words), lowercase, joined by hyphens.
- Each file follows the TASK template's skeleton exactly: the title line, the four fixed fields in order, then the checklist. **Blocked by** names task numbers (`01, 03`) or `None (can start immediately)`; every number it names is an existing task or one you wrote, and lower than its own.
- Every new status line is `` `⬜` ready ``. You write it once; after that only update-status edits it. Every checklist item is unticked.
- Avoid file paths and code in the task text: they go stale. Exception: a snippet a prototype produced that states a decision more precisely than prose; trim it to the decision and say it came from a prototype.

Done when every approved slice has a file; the union of Covers includes every live R and N child of the phase; each Covers line names no ID outside the phase's meta line (an ID of another phase goes back to the user, not into the file); every Blocked by number exists and comes first; and every new status is ready. Report the files written and the frontier: the ready tasks whose blockers are all done (or that have none), which can start now.

### 5. Offer to update JUMPPOINT

Follow the offer protocol in `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` (§ Offer protocol): ask the user whether to update JUMPPOINT now, and only on a yes run update-jumppoint in a subagent, so JUMPPOINT links the new tasks. Never write `docs/JUMPPOINT.md` yourself. Done when the user answered and, on a yes, update-jumppoint has run.
