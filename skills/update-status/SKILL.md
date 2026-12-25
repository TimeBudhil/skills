---
name: update-status
description: Move a task's status (ready, in progress with its branch as the claim, built, verified), or one requirement row's tag without a task, and roll the change up to its requirement tags and its phase in PLAN. Use when a task is claimed or finished, when implement-phase or an implementer reports progress, or when the user wants to fix a wrong status mark by hand.
---

# Update Status

update-status is the only writer of progress marks. Every mark moves through one script, so a run never edits a tag by hand:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/update-status/scripts/update_status.py" \
  --docs docs --phase <NN> --task <NN> --status <status> [--branch <name>] [--force]
```

One requirement row with no task behind it (tweak's, D64) is set the same way, by ID:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/update-status/scripts/update_status.py" \
  --docs docs --row <R2.3> --status <built|verified>
```

It writes that row's tag and rolls its capability up; PLAN, phase docs and task files are left alone. A row that is retired, missing or has no Status cell is refused and nothing is written.

`<status>` is `ready`, `in-progress`, `built` or `verified` (the tags `⬜`, `🟡`, `🔵`, `✅` work too). The tags and their meaning are in `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md`; the Status line's exact text is in `${CLAUDE_PLUGIN_ROOT}/templates/TASK.md`. The script writes both formats; you never type a Status line yourself.

The script is also the pack's one source for the status words and tags, the roll-up rule and the doc read/write helpers: amend's and implement-phase's scripts import it (one documented import at the top of each) instead of copying them.

## Steps

1. **Pick the arguments.** For one row with no task: the row's ID and the new status, run with `--row` (above), then step 3. For a task, from the caller or the user: the phase number, the task number, the new status and, for a claim, the branch name (`git branch --show-current` when it's the current branch). When the user names a task by title, find its file under `docs/phases/NN-slug/tasks/` and use its number. Done when you have the phase, the task, the status and, for a claim, the branch.
2. **Run the script once.** Done when it exits.
3. **Relay the result.** Exit 0: pass the script's output lines back verbatim, including any `phase NN ready to archive` line, which the caller acts on. Non-zero: the move was refused or failed and nothing was written; pass the refusal back as it is, naming the branch that holds the claim. Done when the caller has the script's output, or its refusal, unchanged.

## Claims

- Claiming a task is moving it to `in-progress` with `--branch`. The branch in the Status line is the claim (D10): another window reads it and skips the task.
- A claim on a task held by another branch is refused, as is a claim on a task already `🔵` or `✅`. Report the refusal to the caller, who picks another task.
- **Manual fixes** (only when the user asks): `--force` takes over a stale claim (for example, from a crashed session) or reopens a finished task. Moving a task to `ready` releases its claim.
- Moving to `built` or `verified` keeps the claim's branch unless `--branch` gives a new one.

## Roll-up

After every move the script recomputes, in the same run:

- **Requirement rows:** each R and N row the task's Covers line names (a bare capability such as `R8` stands for all its children) gets the **minimum** status over every task file that names it, in the order ready < in progress < `🔵` < `✅`. So a row reaches `✅` only when its last covering task does. A row no task names stays as it is, and so does a retired row (CONVENTIONS § Status tags). A covered row with no Status cell is named on stderr (`<ID> has no Status cell; not rolled up`): give its table the template's Status column. Each touched capability heading is then rolled up from its children by the CONVENTIONS roll-up rule.
- **Phase:** the phase's row in the PLAN Phases table and the status in its `phase.md` meta line get the CONVENTIONS roll-up of its tasks, so the phase is `✅` only when every task is `✅`. Then the script prints `phase NN ready to archive`. Archiving is the caller's job (implement-phase, or the user following the CONVENTIONS archive steps).

The script writes only task Status lines, REQUIREMENTS tags, the PLAN Status column and the phase meta line's status. JUMPPOINT has one owner, update-jumppoint (R8.4): leave it for that skill to refresh.
