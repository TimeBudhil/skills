---
name: implement-phase
description: Build a phase's tasks on the phase's integration branch, frontier first (tasks whose blockers are all ✅). Each task is claimed through update-status, built test-first with tdd, checked, and marked 🔵 or ✅ honestly, until no frontier task is left. Use when the user runs /implement-phase with a phase number, or asks to build, implement or work through a phase or its tasks.
---

# Implement Phase

_Adapted from Matt Pocock's `implement-spec` skill (MIT, see NOTICE). Kept: the task graph and its frontier, the integration branch, context pointers instead of copied text. Replaced: the tracker (the input is the phase folder) and the outside tdd skill (the pack's own). Added: claims through update-status and the 🔵/✅ distinction._

The goal is a whole phase built on one **integration branch**, every task's status current. The tasks are a **task graph**, not a list: the **frontier** is every `⬜` task whose blockers are all `✅`. This window builds one frontier task at a time, then recomputes the frontier, until it's empty.

## The docs you read

- **Formats:** `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` owns status tags and the archive rule; `${CLAUDE_PLUGIN_ROOT}/templates/TASK.md` owns the task shape (Blocked by, Status line, checklist).
- **The phase:** `docs/phases/NN-slug/phase.md`, whole, and every task file in its `tasks/` folder, whole.
- **Decisions:** grep `docs/REQUIREMENTS.md` for the D-ids the phase doc's meta line names (never read REQUIREMENTS whole).

## Arguments

`/implement-phase NN`: the phase number. The target is every task in the phase. (A task list after the number, `/implement-phase 03 02,04`, is not handled yet: say so and stop.)

## Steps

### 1. Read the graph

Read the docs above. For each task note its number, its `**Blocked by:**` numbers and its Status tag. Done when you can list the frontier.

### 2. Get on the integration branch

- The integration branch is `phase/NN-slug`, from the phase folder's name (`docs/phases/03-build` → `phase/03-build`).
- The **default branch** is `git symbolic-ref --short refs/remotes/origin/HEAD` without its `origin/`; with no remote, `main` if it exists, else `master`.
- If the working tree has uncommitted changes, stop and ask the user what to do with them.
- `git switch phase/NN-slug` if it exists; otherwise `git switch -c phase/NN-slug <default branch>`.
- **Never commit on the default branch.** Before every commit below, `git branch --show-current` must print the integration branch; if it doesn't, stop.

### 3. Work the frontier, one task at a time

Repeat until the frontier is empty:

1. **Recompute the frontier** from the task files' Status lines: `⬜` tasks whose blockers are all `✅`. A `🔵` blocker is not done: its dependants wait. A `🟡` task claimed by another branch is skipped; tell the user which branch holds it and never take it over. A `🟡` task claimed by this branch is a resumed run: continue it from step 5.
2. **Pick** the lowest-numbered frontier task. (Independent frontier tasks run one after another in this window.)
3. **Check for an unrecorded decision.** If building the task needs a choice that neither the phase doc, the task, nor a D-id records, stop and ask the user with AskUserQuestion, giving your recommended option. Don't guess. Carry the answer into the build and list it in the final report as a decision to record.
4. **Claim it** through the `update-status` skill's script, then commit the claim on its own so it is in history before any work:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/skills/update-status/scripts/update_status.py" \
     --docs docs --phase NN --task NN --status in-progress --branch phase/NN-slug
   git add docs && git commit -m "claim: phase NN task NN"
   ```

   A refused claim (non-zero exit) means skip the task: tell the user the script's message and go back to 1.
5. **Build it:** call the Skill tool with `budhil-thijm-skills:tdd`, naming the task file. tdd builds and commits it. Done when its tests pass and its commit is on the integration branch.
6. **Check it.** Run each checklist item's check. Tick (`- [x]`) only an item whose check ran and passed. For each item left unticked, add an `_Unverified:_` line under the checklist saying why it couldn't run. A check that ran and failed is not unverified: fix the build (back to 5).
7. **Set its status:** `verified` if every item is ticked, else `built`, with the same script (`--status verified` or `--status built`). Commit the ticks and the status together: `git add docs && git commit -m "status: phase NN task NN <tag>"`. Keep the script's output lines for the report, including any `phase NN ready to archive`.

### 4. Finish

When the frontier is empty:

- **Report:** the integration branch; each task's final tag; tasks skipped for another branch's claim; tasks still waiting, and the `🔵` blocker or unverified item they wait on; decisions the user gave in step 3.3, to record as D-ids.
- **If update-status printed `phase NN ready to archive`:** tell the user the phase is ready for review and archive. (Review and archive are not run here yet.)
- The user merges the integration branch into the default branch; don't.
- Offer to run the `update-jumppoint` skill so the next window starts from the right place.
