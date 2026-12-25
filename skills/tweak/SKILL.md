---
name: tweak
description: "Make one minor code change on the current branch with no grill, plan or tasks: a code fix, a change to an existing behaviour, or one small behaviour under an existing capability. One agent writes the code and any test and runs the project's tests; the diff and test result are shown and nothing is committed. Anything needing a new capability is sent to the full flow instead. Use when the user runs /tweak with a change, or asks for a quick tweak or small fix without planning it."
---

# Tweak

Make one minor change. This window agrees the change with the user, checks its size and shows the result; one agent writes the code (D63). **Never edit the code yourself, and never commit:** the user commits (D56). There is no JUMPPOINT offer and no other follow-up.

## What you read

- **REQUIREMENTS,** when there is one: only by grep, never whole. Capability headings with `grep -nE '^#{2,3} |^### [RN][0-9]+' docs/REQUIREMENTS.md`, then the rows of the capability the change falls under.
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

### 2. Agree the change

Run `snapshot` to see which files already have uncommitted changes. Tell the user, in a few lines, what behaviour will change and which files you expect to edit, and ask them to go ahead or correct it (with `AskUserQuestion` if it's available, recommended answer go ahead).

If the tweak must edit a file that already has uncommitted changes, name it and ask before anything is edited (D68): go ahead (their changes stay, and the diff shows only the tweak's) or stop. Files with uncommitted changes that the tweak doesn't need are left alone and don't need a question.

Done when the user has agreed the change, and every uncommitted file it needs.

### 3. Hand it to one agent

Run `snapshot` again, right before starting the agent, and keep this id: the user may have edited files while answering.

**Start one agent to write the change** (the Agent tool, `run_in_background: false`): it is `tweak's writer` in `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Agent models, so follow that section's passing the model rule. Brief it:

> Make one code change in `<project root>`: <the agreed change>. Expected files: <files>. When behaviour changes, add or update a test for it. Then run the project's existing tests (<command, if you know it>); if they fail, fix your change and run them again. If the project has no tests, don't set up a test framework; say there are none. Edit nothing under `docs/`. Don't edit or create ignored files (`git check-ignore <path>` tells) or files inside a nested repository; if the change needs one, stop and report which. Don't commit, stage, stash, check out or restore anything. These files have changes the user hasn't committed: <list, or none>. Don't edit any of them except <those the user agreed to, or none>; if you need another, stop and report which. If the change turns out to need a new capability (more than one small behaviour), stop and report why, leaving your edits as they are. Reply with the test command and its result (with the failure output, if any) and the files you changed, or with why you stopped.

One agent does the whole tweak: anything further goes to that same agent (SendMessage), not to a new one.

Done when the agent has replied.

### 4. Check the result

Run `diff <id>` with the id from step 3 as soon as the agent replies, and keep the `finished:` id it prints: it is how `undo` tells the agent's edits from any the user makes while answering.

Before you send the agent on again (below), run `diff <finished>`: any `changed:` file is the user's own edit. Name those files to the user, and pass them to every later `undo` as `--leave`. When the agent replies, run `diff <id>` again and keep the new `finished:` id.

Then, by what the agent reported:

- **Too big** (it found the change needs a new capability): show why and the diff so far, and ask the user what to do with the edits: keep them, or `undo <id> <finished>`. Either way, name the full flow (step 1).
- **It needs a file with uncommitted changes:** ask before it is edited, as in step 2, and on a yes send the agent on.
- **Tests still fail** after its own attempts: show the failures and the diff, and ask the user what to do (D69): have the agent try again with their guidance, keep the edits as they are, or `undo <id> <finished>`. Never decide for them.
- **It needs an ignored file or one in a nested repository:** tweak can't show or undo that edit. Tell the user which file and what to change in it, and leave it to them.
- **The project has no tests:** say so in the report.

Done when the diff is in front of you and every question the agent's reply raised is answered.

### 5. Show the result

In your reply, give the diff from the last `diff <id>` in a `diff` code block as the script printed it (the user can't see your tool output), along with any `not shown:` lines, then the test command and its result, or that the project has no tests. Say that nothing was committed and that no docs were updated.

Done when the user has the diff and the test result.
