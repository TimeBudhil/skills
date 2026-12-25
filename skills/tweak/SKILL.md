---
name: tweak
description: "Make one minor code change on the current branch with no grill, plan or tasks: a code fix, a change to an existing behaviour, or one small behaviour under an existing capability. One agent writes the code and any test and runs the project's tests; the diff and test result are shown and nothing is committed. A change that alters or conflicts with an existing requirement is put to the user first, and the docs are updated only when a requirement is reworded or added. Anything needing a new capability is sent to the full flow instead. Use when the user runs /tweak with a change, or asks for a quick tweak or small fix without planning it."
---

# Tweak

Make one minor change. This window agrees the change with the user, checks its size and shows the result; one agent writes the code (D63). **Never edit the code yourself, and never commit:** the user commits (D56). Docs change only in step 7, through amend. There is no JUMPPOINT offer and no other follow-up.

## What you read

- **REQUIREMENTS,** when there is one: only by grep, never whole. Capability headings with `grep -nE '^#{2,3} |^### [RN][0-9]+' docs/REQUIREMENTS.md`, then the rows of the capability the change falls under (step 2).
- **The code** the change touches, and how the project runs its tests.
- **If `${CLAUDE_PLUGIN_ROOT}` is empty, the plugin root is the folder two levels above this SKILL.md.** Set `CLAUDE_PLUGIN_ROOT` to that absolute path before running a script.

**Free-text answers:** when the user answers a question with `/huh`, `/wait-what` or `?`, follow `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Free-text answers.

## The diff script

```bash
T="${CLAUDE_PLUGIN_ROOT}/skills/tweak/scripts/tweak_diff.py"
python3 "$T" snapshot    # the tree as it is now: `snapshot: <id>`, then `uncommitted: <path>` lines
python3 "$T" diff <id>   # `finished: <finished>`, then only what changed since that snapshot
python3 "$T" undo <id> <finished> [--leave <path> ...]   # put the files that changed between the two back as they were
```

It leaves HEAD, the index and the stash alone. Use `undo` to take the tweak's edits back; `git checkout`, `git restore` or `git stash` would lose the user's own uncommitted changes. If `snapshot` fails (not a git repository), tell the user and stop.

**What it can't see:** ignored files and files inside nested repositories are neither shown nor restored. It never deletes one that was there at the snapshot and never prints an ignored file's contents. `undo` also leaves any file changed since `<finished>`, and anything it can't restore without losing something else. It names each on a `left:` line and exits 2: pass those lines on to the user, and never finish the job by hand.

## Process

### 1. Check the size

Find the code the request touches. It fits tweak when it is a code fix, a change to a behaviour that already exists (its requirement may need rewording), or one small behaviour under an existing capability (D55). Without a REQUIREMENTS, judge the same way from the code.

A request that needs a **new capability** (something no existing capability covers, or too much for one small behaviour) stops here: change no file, start no agent, say why it doesn't fit, and name the full flow: `/budhilthijm-skills:grill-requirements` to add the requirement, then `to-plan`, `to-phase-doc`, `to-tasks` and `implement-phase`.

Done when the change fits, or you've stopped with the full flow named.

### 2. Compare with the requirements

Without a `docs/REQUIREMENTS.md`, skip to step 3. Otherwise grep every row of each capability the change touches, before any code or doc is written (`grep -nE '^\| R2\.[0-9]+ \|' docs/REQUIREMENTS.md` for R2) and compare the change with each row's requirement and acceptance criterion:

- **The code falls short of a row** (a bug fix) or the change alters no behaviour: nothing conflicts and no requirement changes.
- **A small new behaviour** that no row states and none contradicts: it will be a new child row (step 7).
- **The change alters or conflicts with a row,** even when the user asked for exactly that behaviour: tell them plainly, giving for each such row the row's ID, its current text and acceptance criterion, and what differs. Then ask what to do (with `AskUserQuestion` if it's available): **reword the row through amend** (show the row's proposed new text and criterion with this option; the change goes ahead, step 7 rewords it), **adjust the tweak** so it fits the row (say how), or **stop** (nothing is changed).

**Show the blast radius before they pick.** A reword also reaches the phases and tasks that reference the row. So draft the new text and criterion, then preview them with amend's own scripts, which write nothing without `--flag`:

```bash
A="${CLAUDE_PLUGIN_ROOT}/skills/amend/scripts"
python3 "$A/amend.py" --docs docs --change <ID> "<new text>" [--criterion <ID> "<new criterion>"] --dry-run
python3 "$A/propagate.py" --docs docs --ids <ID>[,<ID>...]
```

With the reword option, list every phase and task the second one prints: each `stale` line is a started phase doc or claimed task that will get a stale flag, each `update` line an unstarted doc that may be edited. If it prints neither, say no phase or task is affected.

Never decide that silently: no agent starts and nothing is written until the user has picked. A conflict you only see later (in the agent's diff or reply) is put to them the same way, with taking the edits back (step 5's `undo`) as part of stopping.

Done when you know which rows stay, which one is reworded and what row is added, and the user has picked for every conflict.

### 3. Agree the change

Run `snapshot` to see which files already have uncommitted changes. Tell the user, in a few lines, what behaviour will change and which files you expect to edit, and ask them to go ahead or correct it (with `AskUserQuestion` if it's available, recommended answer go ahead).

If the tweak must edit a file that already has uncommitted changes, name it and ask before anything is edited (D68): go ahead (their changes stay, and the diff shows only the tweak's) or stop. Files with uncommitted changes that the tweak doesn't need are left alone and don't need a question. Docs the tweak will write count too: `docs/REQUIREMENTS.md` and `docs/HISTORY.md` when step 2 found a requirement to reword or add, and for a reword every phase doc, task file and `docs/PLAN.md` that step 2's preview listed.

When a requirement will be reworded or added, say which in the same message, and ask why if the request gives no reason: amend records the user's own why.

Done when the user has agreed the change, and every uncommitted file it needs.

### 4. Hand it to one agent

Run `snapshot` again, right before starting the agent, and keep this id: the user may have edited files while answering.

**Start one agent to write the change** (the Agent tool, `run_in_background: false`): it is `tweak's writer` in `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Agent models, so follow that section's passing the model rule. Brief it:

> Make one code change in `<project root>`: <the agreed change, with the row's new text and criterion when one is reworded or added>. Expected files: <files>. When behaviour changes, add or update a test for it. Then run the project's existing tests (<command, if you know it>); if they fail, fix your change and run them again. If the project has no tests, don't set up a test framework; say there are none. Don't read anything under `docs/` beyond what this brief gives you, and edit nothing there. Don't edit or create ignored files (`git check-ignore <path>` tells) or files inside a nested repository; if the change needs one, stop and report which. Don't commit, stage, stash, check out or restore anything. These files have changes the user hasn't committed: <list, or none>. Don't edit any of them except <those the user agreed to, or none>; if you need another, stop and report which. If the change turns out to need a new capability (more than one small behaviour), stop and report why, leaving your edits as they are. Reply with the test command and its result (with the failure output, if any) and the files you changed, or with why you stopped.

One agent does the whole tweak: anything further goes to that same agent (SendMessage), not to a new one.

Done when the agent has replied.

### 5. Check the result

Run `diff <id>` with the id from step 4 as soon as the agent replies, and keep the `finished:` id it prints: it is how `undo` tells the agent's edits from any the user makes while answering.

Before you send the agent on again (below), run `diff <finished>`: any `changed:` file is the user's own edit. Name those files to the user, and pass them to every later `undo` as `--leave`. When the agent replies, run `diff <id>` again and keep the new `finished:` id.

Then, by what the agent reported:

- **Too big** (it found the change needs a new capability): show why and the diff so far, and ask the user what to do with the edits: keep them, or `undo <id> <finished>`. Either way, name the full flow (step 1).
- **It needs a file with uncommitted changes:** ask before it is edited, as in step 3, and on a yes send the agent on.
- **Tests still fail** after its own attempts: show the failures and the diff, and ask the user what to do (D69): have the agent try again with their guidance, keep the edits as they are, or `undo <id> <finished>`. Never decide for them.
- **It needs an ignored file or one in a nested repository:** tweak can't show or undo that edit. Tell the user which file and what to change in it, and leave it to them.
- **The project has no tests:** say so in the report.

Done when the diff is in front of you and every question the agent's reply raised is answered.

### 6. Show the result

In your reply, give the diff from the last `diff <id>` in a `diff` code block as the script printed it (the user can't see your tool output), along with any `not shown:` lines, then the test command and its result, or that the project has no tests. Say that nothing was committed.

Done when the user has the diff and the test result.

### 7. Update the docs

Do this only after the tests passed, or after the user's answer when they didn't (or there are none). Edits taken back with `undo` change no docs.

- **No `docs/REQUIREMENTS.md`:** say no docs were updated, and stop here.
- **No requirement changed** (a bug fix, a code fix, a behaviour the rows already state): leave `docs/` untouched and say so.
- **A row is reworded, or a new child row added:** run amend (the Skill tool, `budhilthijm-skills:amend`; if it isn't installed, follow `${CLAUDE_PLUGIN_ROOT}/skills/amend/SKILL.md`), and tell it that tweak runs it, so its § When tweak runs amend applies. Word the row for what the code now does, acceptance criterion included.

Then tag each row amend changed or added, through update-status (D64):

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/update-status/scripts/update_status.py" --docs docs --row <ID> --status <verified|built>
```

`verified` (`✅`) only when that row's acceptance check ran on the finished code and passed: a test that asserts it was in the passing run, or you ran the check yourself (outside the project's files). Otherwise `built` (`🔵`): no tests and no other check, a check that couldn't run, or tests the user chose to leave failing. The script rolls the capability up. Don't edit PLAN: the coverage rule counts the row under the phase that already holds its capability.

End by naming each doc changed, with the row's ID, its text before and after and its tag, or that no docs were updated.

Done when every changed requirement has its row, HISTORY entry and tag, or the user knows no docs changed.
