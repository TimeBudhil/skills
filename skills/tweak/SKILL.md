---
name: tweak
description: "Make one quick code change on the current branch with no grill, plan or tasks: a fix, a changed behaviour or an addition, new capabilities included. One agent writes the code and any test and runs the project's tests; the finished diff is checked against the request and the requirements, shown with the test result, and nothing is committed. The docs catch up afterwards, through amend. A potential conflict with an existing requirement is put to the user, and so is a request that is clearly too big for a quick change. Use when the user runs /tweak with a change, or asks for a quick tweak, small fix or small addition without planning it."
---

# Tweak

Make one change quickly: a fix, a changed behaviour or an addition. This window asks what it has to, checks the finished diff and shows the result; one agent writes the code (D63). **Never edit the code yourself, and never commit:** the user commits (D56). The code comes first and the docs catch up afterwards, in step 7, through amend. There is no JUMPPOINT offer and no other follow-up.

## What you read

- **REQUIREMENTS,** when there is one: only by grep, never whole. Capability headings with `grep -nE '^#{2,3} |^### [RN][0-9]+' docs/REQUIREMENTS.md`, then the rows the change is likely to touch (step 2).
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

Find the code the request touches. Tweak takes a code fix, a change to a behaviour that already exists, or an addition, including one that needs a new capability.

Only a request that is **clearly too big** for a quick change (a whole subsystem, several new capabilities, or design choices that need their own planning) stops to ask: say why, and let the user choose (with `AskUserQuestion` if it's available): **go ahead as a tweak anyway**, or **use the full planning flow** (`/budhilthijm-skills:grill-requirements`, then `to-plan`, `to-phase-doc`, `to-tasks` and `implement-phase`), which ends the tweak. A smaller first step you offer alongside is labelled `AI-generated suggestion:`. Change no file and start no agent before they answer. When in doubt, it isn't too big.

Done when the change goes ahead as a tweak, or the user has picked the full flow.

### 2. Compare with the requirements

Without a `docs/REQUIREMENTS.md`, skip to step 3. Otherwise make a quick grep of the likely rows before any code is written: find the capabilities the change touches by their headings, then their rows (`grep -nE '^\| R2\.[0-9]+ \|' docs/REQUIREMENTS.md` for R2). Compare the change with each row's requirement and acceptance criterion. A fix that brings the code back to its row, and an addition no row contradicts, conflict with nothing: **no conflict means no question.**

When you pick up a potential conflict (the change alters what a row says, or could contradict it), here or in step 6, ask, even when the user asked for exactly that behaviour. **Ask like this:** tell them plainly, giving for each such row the row's ID, its current text and acceptance criterion, and what differs. Then ask what to do (with `AskUserQuestion` if it's available):

- **reword the row through amend** (the change goes ahead, and step 7 rewords it), shown with the new text and criterion as below;
- **adjust the tweak** so it fits the row (say how);
- **stop** (nothing more is changed; once code exists, stopping takes the tweak's edits back with step 5's `undo`).

**Print the drafted wording with this label, word for word** (`CONVENTIONS.md` § AI-generated suggestions), in place of any heading of your own:

```text
1. Reword R2.1 through amend
   AI-generated suggestion for R2.1:
   - Requirement: <new text>
   - Acceptance criterion: <new criterion>
```

**Show the blast radius before they pick.** A reword also reaches the phases and tasks that reference the row. So draft the new text and criterion first, then preview them with amend's own scripts, which write nothing without `--flag`:

```bash
A="${CLAUDE_PLUGIN_ROOT}/skills/amend/scripts"
python3 "$A/amend.py" --docs docs --change <ID> "<new text>" [--criterion <ID> "<new criterion>"] --dry-run
python3 "$A/propagate.py" --docs docs --ids <ID>[,<ID>...]
```

With the reword option, list every phase and task the second one prints: each `stale` line is a started phase doc or claimed task that will get a stale flag, each `update` line an unstarted doc that may be edited. If it prints neither, say no phase or task is affected.

Never decide a conflict silently: the work waits until the user has picked.

Done when you know which rows the change is likely to reword or add, and the user has picked for every conflict.

### 3. See what is already changed, then start

Run `snapshot` to see which files already have uncommitted changes. Then start: don't wait for a go-ahead.

Besides a clearly too-big request (step 1) and a potential conflict (step 2), ask before coding only in these two cases:

- **The request can be read more than one way:** give the readings and let the user pick.
- **The tweak must edit a file that already has uncommitted changes:** name it and ask before anything is edited (D68): go ahead (their changes stay, and the diff shows only the tweak's) or stop. Files with uncommitted changes that the tweak doesn't need are left alone and don't need a question. Docs the tweak will write count too: `docs/REQUIREMENTS.md` and `docs/HISTORY.md` when a requirement will be reworded or added, `docs/GLOSSARY.md` when amend would add a term to it, and for a reword every phase doc, task file and `docs/PLAN.md` that step 2's preview listed.

Done when you know the change and the expected files, and the user has answered any question those two cases raised.

### 4. Hand it to one agent

Run `snapshot` again, right before starting the agent, and keep this id: the user may have edited files since step 3.

**Start one agent to write the change** (the Agent tool, `run_in_background: false`): it is `tweak's writer` in `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Agent models, so follow that section's passing the model rule. Brief it:

> Make one code change in `<project root>`: <the change, with the row's new text and criterion when the user agreed to a reword>. Expected files: <files>. When behaviour changes, add or update a test for it. Then run the project's existing tests (<command, if you know it>); if they fail, fix your change and run them again. If the project has no tests, don't set up a test framework; say there are none. Don't read anything under `docs/` beyond what this brief gives you, and edit nothing there. Don't edit or create ignored files (`git check-ignore <path>` tells) or files inside a nested repository; if the change needs one, stop and report which. Don't commit, stage, stash, check out or restore anything. These files have changes the user hasn't committed: <list, or none>. Don't edit any of them except <those the user agreed to, or none>; if you need another, stop and report which. If the change turns out far bigger than this brief (a whole subsystem, or design choices it doesn't settle), stop and report why, leaving your edits as they are. Reply with the test command and its result (with the failure output, if any) and the files you changed, or with why you stopped.

One agent does the whole tweak: anything further goes to that same agent (SendMessage), not to a new one.

Done when the agent has replied.

### 5. Check the result

Run `diff <id>` with the id from step 4 as soon as the agent replies, and keep the `finished:` id it prints: it is how `undo` tells the agent's edits from any the user makes while answering.

**The user may have edited files while the agent ran,** and the diff can't tell those from the agent's. Compare every `changed:` path with the files the agent reported. Name any other to the user as possibly theirs, and ask whether they changed it. A file that is theirs goes to every later `undo` as `--leave`, and isn't counted as the agent's (not under `Changed:` or `Extra:`). Run no `undo` before they answer.

Before you send the agent on again (below), run `diff <finished>`: any `changed:` file is the user's own edit. Name those files to the user, and pass them to every later `undo` as `--leave`. When the agent replies, run `diff <id>` again and keep the new `finished:` id.

Then, by what the agent reported:

- **Too big** (it found the change far bigger than the brief): show why and the diff so far, and ask the user as in step 1, with undo as a further option: go ahead as a tweak anyway (send the agent on), use the full planning flow (their edits stay as they are), or `undo <id> <finished>`. Label a smaller step you offer `AI-generated suggestion:`.
- **It needs a file with uncommitted changes:** ask before it is edited, as in step 3, and on a yes send the agent on.
- **Tests still fail** after its own attempts: show the failures and the diff, and ask the user what to do (D69): have the agent try again with their guidance, keep the edits as they are, or `undo <id> <finished>`. Never decide for them.
- **It needs an ignored file or one in a nested repository:** tweak can't show or undo that edit. Tell the user which file and what to change in it, and leave it to them.
- **The project has no tests:** say so in the report.

Done when the diff is in front of you and every question the agent's reply raised is answered.

### 6. Check the diff yourself, then show it

Before the user sees it, check the diff from the last `diff <id>` yourself:

- **Against the request:** is everything they asked for there, and is any file or behaviour extra? Extra is a file or behaviour the request doesn't need, even when a project instruction (CLAUDE.md) or the agent's own judgement called for it. What the request needs to work isn't extra, and isn't asked about: a new command's input checks, error messages and usage line, or a test the agent added for the change.
- **Against the requirements** (skip without a REQUIREMENTS): grep the rows of every capability the diff touches and compare what the code now does with each.

Something missing: send the same agent on to finish it (step 5's rules), then check again.

Then reply. The result opens with this exact block, above the diff:

```text
Asked:     <the request in a few words>
Changed:   <files>
Extra:     <what wasn't asked for, or none>
Conflicts: <row IDs, or none>
```

Below it give the diff in a `diff` code block as the script printed it (the user can't see your tool output): each file's diff whole, copied unchanged. When the diff is too long to copy exactly (over about 200 lines), don't shorten or retype it: name the changed files and give the `diff <id>` command, with the script's full path and the real id, that prints it. Then give any `not shown:` lines, then the test command and its result, or that the project has no tests. Say that nothing was committed.

When there is something extra, or a conflict the user hasn't settled, end that reply by asking, and don't call the work done or touch docs until they answer:

- **Extra:** keep it, adjust it (say how; send the agent on), or `undo <id> <finished>`.
- **Conflict:** as step 2 says, label and preview included: reword the row, adjust the tweak, or stop with `undo <id> <finished>`.

After an adjustment, check again from the top.

Done when the reply opens with the `Asked:` / `Changed:` / `Extra:` / `Conflicts:` block above the diff and test result, nothing asked for is missing, and the user has answered for everything extra and every conflict.

### 7. Update the docs

Do this only after the tests passed, or after the user's answer when they didn't (or there are none). Wait for step 6's answers first. Edits taken back with `undo` change no docs.

- **No `docs/REQUIREMENTS.md`:** say no docs were updated, and stop here.
- **No requirement changed** (a bug fix, a code fix, a behaviour the rows already state): leave `docs/` untouched and say so.
- **A requirement changed or the behaviour is new:** run amend (the Skill tool, `budhilthijm-skills:amend`; if it isn't installed, follow `${CLAUDE_PLUGIN_ROOT}/skills/amend/SKILL.md`), and tell it that tweak runs it, so its § When tweak runs amend applies. Amend rewords a row, adds a child row under the capability that covers the behaviour, or, when none does, adds a new capability. Word the row for what the code now does, acceptance criterion included, and when you show that wording for approval, print it under amend's label, word for word: `AI-generated suggestion for <ID>:` (`CONVENTIONS.md` § AI-generated suggestions). The why is the user's: take it from their request, and ask for it only when the request gives none. If amend would write a doc that step 3's `uncommitted:` lines name and they haven't agreed to, ask before it does (D68).

Then tag each row amend changed or added, through update-status (D64):

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/update-status/scripts/update_status.py" --docs docs --row <ID> --status <verified|built>
```

`verified` (`✅`) only when that row's acceptance check ran on the finished code and passed: a test that asserts it was in the passing run, or you ran the check yourself (outside the project's files). Otherwise `built` (`🔵`): no tests and no other check, a check that couldn't run, or tests the user chose to leave failing. The script rolls the capability up. Don't edit PLAN: its coverage rule (`${CLAUDE_PLUGIN_ROOT}/templates/PLAN.md` § Rules) already covers a row tweak adds (D64).

End by naming each doc changed, with the row's ID, its text before and after and its tag, or that no docs were updated.

Done when every changed requirement has its row, HISTORY entry and tag, or the user knows no docs changed.
