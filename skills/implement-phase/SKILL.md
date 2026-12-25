---
name: implement-phase
description: Build a phase's tasks, or a chosen subset, on the phase's integration branch, frontier first (tasks whose blockers are all ✅). Each task is claimed through update-status so parallel windows never collide, built test-first with tdd by an implementer subagent in its own worktree, merged back, and marked 🔵 or ✅ honestly, until no frontier task is left. When the whole phase is ✅ it reviews the branch with review-phase, fixes the findings, writes the HISTORY summary, archives the phase folder, commits JUMPPOINT on the phase branch and hands the branch over by the project's merge mode. Use when the user runs /implement-phase with a phase number (and optionally task numbers), or asks to build, implement or work through a phase or its tasks.
---

# Implement Phase

_Adapted from Matt Pocock's `implement-spec` skill (MIT; see README § NOTICE and LICENSE). Kept: the task graph and its frontier, the integration branch, context pointers instead of copied text, background implementer subagents in their own worktrees, a merger step, and worktree cleanup. Replaced: the tracker (the input is the phase folder) and the outside tdd and review skills (the pack's own tdd and review-phase). Added: claims through update-status, a task-subset argument, the 🔵/✅ distinction, and archiving._

The goal is a phase (or the tasks you were given) built on one **integration branch**, every task's status current. The tasks are a **task graph**, not a list: the **frontier** is every `⬜` task whose blockers are all `✅`. This window is the orchestrator: it claims frontier tasks, hands each to an **implementer subagent** in its own worktree, merges each one back, and recomputes the frontier until it's empty. Other windows may be doing the same on the same phase; the claims keep you apart.

## The docs you read

- **Formats:** `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` owns status tags and the archive rule; `${CLAUDE_PLUGIN_ROOT}/templates/TASK.md` owns the task shape (Blocked by, Status line, checklist).
- **The phase:** `docs/phases/NN-slug/phase.md` and the task files in its `tasks/` folder, whole. Read them as they are on the integration branch (`git show phase/NN-slug:<path>`), which is where claims live; the checkout you're in may be behind.
- **Decisions:** grep `docs/REQUIREMENTS.md` for the D-ids the phase doc's meta line names (never read REQUIREMENTS whole).
- **If `${CLAUDE_PLUGIN_ROOT}` is empty** (the pack runs from a checkout, not an installed plugin): the plugin root is the folder that holds this skill's `skills/` folder, two levels above this SKILL.md. Set `CLAUDE_PLUGIN_ROOT` to that absolute path before running the script, and use it for every `templates/` and `skills/` path here and in the briefs.

## The script

Every branch, claim and worktree move goes through one script, run from the project root:

```bash
P="${CLAUDE_PLUGIN_ROOT}/skills/implement-phase/scripts/phase_git.py"
python3 "$P" status  --phase NN [--tasks 02,04]   # each target: frontier, waiting on…, claimed by <branch> (live | stale: …), done
python3 "$P" claim   --phase NN --task NN         # claim a frontier task; prints `claimed NN branch … worktree …`
python3 "$P" claim   --phase NN --task NN --stack # first claim only: start the phase branch from its unmerged blocker's branch
python3 "$P" claim   --phase NN --task NN --base B # first claim only: start it from B, when a dev-flow override says so
python3 "$P" land    --phase NN --task NN         # merge its branch, set 🔵/✅ from its checklist, remove its worktree
python3 "$P" cleanup --phase NN --tasks 01,02     # remove your tasks' leftover worktrees
python3 "$P" fix     --phase NN                   # open the review-fixes worktree; prints `fixes branch … worktree …`
python3 "$P" land    --phase NN --fixes           # merge the review fixes back, remove that worktree
python3 "$P" archive --phase NN --choices "…" "…" # HISTORY entry, confirm it, delete the folder, collapse PLAN: one commit
python3 "$P" jumppoint --phase NN                 # open the jumppoint worktree at the tip; prints `jumppoint worktree …`
python3 "$P" land    --phase NN --jumppoint       # commit its JUMPPOINT on the integration branch, remove that worktree
python3 "$P" handover --phase NN                  # act on the merge mode: by hand, push + PR, or push + watch CI + merge (attribution check first)
```

- The integration branch is `phase/NN-slug`, made from the default branch on the first claim. Parallel phases (PLAN names neither in the other's Blocked by) each branch from the default branch and merge in any order (D43). When a phase in PLAN's Blocked by is built on its own phase branch but not on the default branch, the first claim asks instead (exit 4, see step 2.3); `status` names that blocker before any claim. The script commits to it from throwaway checkouts and publishes with a compare-and-swap, so it never needs the branch checked out and **never commits on the default branch**. Don't check the integration branch out yourself, and don't commit to it by hand.
- A claim moves the task to `🟡` with its task branch `phase/NN-slug-tNN` through the `update-status` skill's script, commits that on the integration branch before any work, and opens the worktree `.worktrees/NN-slug-tNN` on the task branch. Exactly one window wins a claim; the others get exit 2.
- **Your tasks** are the ones whose `claim` printed `claimed NN …` in this run, and only those. Every other `🟡` task belongs to another window, even when its worktree sits next to yours: never brief an implementer for it, land it, or clean it up.
- Exit 2 (claim refused) or 3 (land refused, or handover stopped) prints why. Exit 4 means the claim needs the user's answer (an unmerged blocker, step 2.3). Exit 1 is an error: stop and show it to the user.

## Arguments

`/implement-phase NN [list]`: the phase number, then an optional comma list of task numbers (`/implement-phase 03 02,04`). The **targets** are the listed tasks, or every task in the phase with no list. Either way only frontier targets are started; a target waiting on a blocker outside the list just waits. Pass the list as `--tasks` to `status`. An unknown task number is an error: say so and stop.

**Free-text answers:** when the user answers a question with `/huh`, `/wait-what` or `?`, follow `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Free-text answers.

## Steps

### 1. Read the graph

If the working tree has uncommitted changes, stop and ask the user what to do with them. Run `status --phase NN [--tasks …]` and read the docs above.

**Dev-flow override** (`CONVENTIONS.md` § Dev flow, D39): if the project has a `docs/flows/dev-*.md` (`status` prints each as `dev flow override: …`), read it whole before going on, and follow it where it differs from § Dev flow; the default steps it doesn't cover still apply. Where it changes a git step the script takes, pass the matching option (a phase branch that starts from another branch: `claim … --base <branch>` on the first claim); a step the script can't take as the override says: tell the user and stop before that step.

**Stale flags** (CONVENTIONS § Stale flags): grep the phase doc and the targets' task files for `**Stale:**`. For each flag, grep HISTORY for the entry it names, show the user the entry and the doc it flags, and reconcile that doc with it (edit only what the entry changed), with the user's yes. Then delete the flag line and commit the doc on your current branch. A flag the user wants kept stays, and its task isn't started this run.

Done when you can list the frontier targets, and every stale flag in them is cleared or kept by the user's choice.

### 2. Work the frontier

Repeat until no target is frontier and no implementer is running:

1. **Recompute** with `status`. For each target that isn't one of your tasks:
   - **claimed, live:** another window holds it. Skip it and tell the user which branch. It may open the frontier later; keep recomputing.
   - **claimed, stale** (its branch is gone, or has had no commit for a day): report it to the user with its branch and why it looks stale. **Never take it over** and never release it yourself: the user decides whether it's dead (they release it with the `update-status` skill, see its Claims section).
   - **waiting on:** not startable yet. **done:** nothing to do.
2. **Check each frontier target for an unrecorded decision.** If building it needs a choice that neither the phase doc, the task, nor a D-id records, ask the user with AskUserQuestion, giving your recommended option. Don't guess. Put the answer in the implementer's brief and list it in the final report as a decision to record.
3. **Claim** every frontier target: `claim --phase NN --task NN`. A refusal (exit 2) means another window got there first: it is not your task. Skip it and tell the user the script's message.
   - **Exit 4, unmerged blocker** (only on the phase's first claim, D42): a blocking phase is built on its phase branch but not on main. Ask the user each time, with AskUserQuestion, showing the script's message: **wait** (claim nothing; stop the run and report that the phase waits on the blocker's merge) or **stack** (claim again with `--stack`: the phase branch starts from the blocker's branch, so its PR carries the blocker's commits until that merges). Never pick for the user, and don't reuse an answer from an earlier run.
4. **Brief one implementer subagent per task you just claimed** (use the worktree and branch its `claimed` line printed), all in one message, in the background (Agent tool, `run_in_background: true`; model: `implementer` in CONVENTIONS § Agent models), so independent tasks build at once. Brief with pointers, not copied text:

   > Build phase NN task NN of this project. Work only in the worktree `<worktree>` (branch `<branch>`); `cd` there first and confirm `git branch --show-current` prints `<branch>`. Read `docs/phases/NN-slug/phase.md` and `docs/phases/NN-slug/tasks/<file>` there, whole, and `${CLAUDE_PLUGIN_ROOT}/templates/TASK.md` for the checklist rules. Call the Skill tool with `budhilthijm-skills:tdd` to build the task (if that skill isn't installed, read `${CLAUDE_PLUGIN_ROOT}/skills/tdd/SKILL.md` and follow it); commit on `<branch>` only. Fixtures: <fixtures>. Headless runs: at most <headless-run budget>, only for checklist items that need one. Then run each checklist item's check: tick (`- [x]`) only an item whose check ran and passed; for each item left unticked add an `_Unverified:_` line under the checklist saying why it couldn't run. A check that ran and failed means the build isn't done: fix it. Don't change the Status line. Before reporting, `git merge phase/NN-slug` into your branch, rerun the tests and commit. If you need a decision nobody recorded, stop and report the question instead of guessing. Report in three lines: what you built, which items are ticked, and anything unverified. <decisions from 2.2, if any>

   Fill `<fixtures>` with where the phase doc's Fixtures bullet says the test projects live (outside the repo for throwaway ones), and `<headless-run budget>` with a number (one or two per task is usual; `0` when nothing needs one).

5. **Merge each of your tasks back as its implementer reports** (the merger step): `land --phase NN --task NN`. Pass on its output lines, including any `phase NN ready to archive`.
   - **Exit 3, conflicts with the tip:** another task landed first. In the task's worktree, `git merge phase/NN-slug`, resolve the conflicts keeping both tasks' behaviour, rerun the tests, commit, and land again. Use a merger subagent for this if the conflict is more than a few lines (model: `merger` in CONVENTIONS § Agent models).
   - **Exit 3, uncommitted changes:** the implementer left work uncommitted. Send it back to commit (SendMessage), then land again.
   - **The implementer reported a question:** ask the user (as in 2.2), send the answer back, and land when it reports again.
6. A landed task, yours or another window's, can open the frontier: go back to 1 and start the newly ready targets while others are still running.

Done when `status` shows no frontier target, none of your implementers is running, and each of your tasks has landed.

### 3. Finish the tasks

When no target is frontier and none of your implementers is running (targets another window holds don't keep you waiting):

- **Clean up:** `cleanup --phase NN --tasks <your tasks>`. It removes your tasks' worktrees whose work is merged and releases your claims that never got work; it leaves other windows' worktrees alone. It keeps, and names, a worktree with unmerged commits: tell the user. Done when it prints `no worktrees left`, or you've reported what it kept.
- **Report:** the integration branch; each target's final tag; tasks skipped for another branch's claim, live or stale, with the branch; tasks still waiting, and the `🔵` blocker or unverified item they wait on; decisions the user gave in 2.2, to record as D-ids.
- **If land printed `phase NN ready to archive`** (in this run or an earlier one: every task is `✅` in `status`), go on to step 4. Otherwise skip to step 7.

### 4. Review, fix and archive

Only when every task of the phase is `✅`, never for a subset that leaves others open.

1. **Review.** Call the Skill tool with `budhilthijm-skills:review-phase` for phase NN on branch `phase/NN-slug`. Keep its findings.
2. **Fix in one pass.** If there are findings: `fix --phase NN`, then brief one implementer subagent (foreground; model: `review fixes` in CONVENTIONS § Agent models) with the worktree and branch it printed and the findings list as is: "Fix every hard finding, and each judgement finding you agree with, test-first with `budhilthijm-skills:tdd` (or `${CLAUDE_PLUGIN_ROOT}/skills/tdd/SKILL.md` if it isn't installed); commit on `<branch>` only. Leave the Status lines alone. Report one line per finding: fixed, or why not." Then `land --phase NN --fixes`.
3. **Re-review** once with review-phase. Findings still open after the second review go to the user in the report; don't loop again. No findings in 1: skip 2 and 3.
4. **Archive.** Follow `CONVENTIONS.md` § Archiving a phase, through the script: `archive --phase NN --choices "<choice>" …`, one quoted string per notable choice that isn't a D-id (from the implementers' reports, the review and the decisions in 2.2; none is fine). It writes the HISTORY entry, confirms it's there, deletes the folder and collapses PLAN in one commit on the integration branch, or publishes nothing. **Exit 3** means the phase isn't ready or the HISTORY write failed: the folder stays; show the user the message and stop.

Done when the script printed the archive commit, or you stopped on exit 3 and showed the user why.

### 5. JUMPPOINT on the phase branch

Only after step 4 archived the phase. This replaces `CONVENTIONS.md` § Offer protocol's question (its implement-phase exception, D30): don't ask "update JUMPPOINT now?"; always run update-jumppoint, so one merge carries the code, the archive and the next step.

1. **Open** `jumppoint --phase NN`. It prints the worktree, a checkout of the integration tip with the archive in it.
2. **Run update-jumppoint in one subagent** (Agent tool, foreground; model: `update-jumppoint` in CONVENTIONS § Agent models), with this brief, and do nothing else with JUMPPOINT yourself:

   > Work only in the worktree `<worktree>`; `cd` there first. Run the update-jumppoint skill on its docs/ (call the Skill tool with `budhilthijm-skills:update-jumppoint`, or read `${CLAUDE_PLUGIN_ROOT}/skills/update-jumppoint/SKILL.md` and follow it) as implement-phase's relay: reply first with only your AI-generated suggested next steps, then wait for my answer. Write only `docs/JUMPPOINT.md`, don't commit, and reply with exactly one line at the end, ending with the new-window line: run its script with `--branch phase/NN-slug`, the branch that will hold JUMPPOINT.

3. **Relay, in two steps** (D48, D67, § Offer protocol step 4). The subagent replies `AI-generated suggested next steps:` with 3–4 numbered steps, each with its command. Ask the user one question, saying the options are AI-generated suggestions (`AskUserQuestion` if it's available, the steps as the options with the first recommended, free text allowed). Send the answer back to the same subagent (SendMessage). It writes JUMPPOINT with the user's pick or own text as the main step and the rest as alternatives, and replies with its one line: show it to the user as is. Don't read JUMPPOINT yourself.
4. **Commit** `land --phase NN --jumppoint`. It commits JUMPPOINT on the integration branch, never on the default branch, and removes the worktree. Exit 3 means JUMPPOINT is unchanged or something else changed in the worktree: show the message, send it back to the subagent, and land again.

Done when land printed `committed docs/JUMPPOINT.md on phase/NN-slug`.

### 6. Hand over by the merge mode

Run `handover --phase NN`. It reads the project's merge-mode decision from REQUIREMENTS on the integration branch (only the `- **D<n>:** Merge mode:` decision lines count, never prose that mentions it; the last one wins, D49) and acts on it (`CONVENTIONS.md` § Dev flow, D24):

- **`by hand`:** stops; nothing is pushed and the attribution check isn't run. No merge-mode decision means `by hand` too. Tell the user to run the attribution check command it prints (`python3 …/check_attribution.py --branch phase/NN-slug --base <default branch>`) before pushing, then push `phase/NN-slug` and merge it into the default branch.
- **Attribution check, in both push modes** (R22.2, D45, D46): before `git push`, handover runs `check_attribution.py` on the integration branch's own commits (`CONVENTIONS.md` § Dev flow step 6; README § Attribution check says what it flags and cleans). Show the user every `cleaned` and `pushed` line of its `attribution:` output; a `pushed` line doesn't stop the push. If the check itself fails, handover exits 1 with nothing pushed: show the error.
- **`push + PR`:** pushes the integration branch to `origin` and opens a PR into the default branch with `gh`; it prints the PR. Give the user the link; the user merges it.
- **`push + watch CI + merge`:** as `push + PR`, then watches the PR's CI and merges it only when every check is green. On red or pending CI it stops (exit 3) with the failure shown and no merge: show the user its output as is. Red CI is the user's to handle (D41, N6.4): on red or pending, attempt no fix, commit nothing, and don't run handover again.

It refuses (exit 3) before the archive or before JUMPPOINT is committed: finish step 4 or 5 first. A line it printed as `ignored` names a malformed merge-mode decision: tell the user to fix it with amend.

Done when handover printed its mode and stopped (by hand: you gave the user the attribution check command), or printed its `attribution:` lines and opened the PR, or merged it, or stopped on CI and you showed the user why.

### 7. Hand over

- The user merges the integration branch into the default branch unless step 6 merged it; don't merge it yourself. A new window sees the next step only once that merge is done, unless gather-jumppoint is given the phase branch (the command in step 5's line).
- **If the phase wasn't archived this run** (step 3 skipped here): end with `CONVENTIONS.md` § Offer protocol (the update-jumppoint offer). After step 6, don't offer it: JUMPPOINT is already on the phase branch.

Done when the user has the step 3 report (and step 6's result), and, without an archive, has answered the offer (on a yes, update-jumppoint has run).
