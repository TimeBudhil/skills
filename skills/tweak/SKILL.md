---
name: tweak
description: "Make one quick code change on its own branch with no grill, plan or tasks: a fix, a changed behaviour or an addition, new capabilities included. One agent writes, tests and commits it in a separate worktree; the result is checked against the request and the requirements and summarized, and the user accepts it (merged, docs included), adjusts it, keeps the branch or rejects it. Use when the user runs /tweak with a change, asks for a quick tweak, small fix or small addition without planning it, or wants to pick up a kept tweak."
---

# Tweak

Make one change on a branch of its own; the user decides whether it comes in (D56). One agent writes the code (D63): **never edit the code yourself.** The user's checkout changes only through `accept`: run no `checkout`, `restore`, `stash`, `reset` or `merge` there, and never push. There is no JUMPPOINT offer and no other follow-up.

Run `python3 "${CLAUDE_PLUGIN_ROOT}/skills/tweak/scripts/tweak_git.py"` followed by `start "<a few words>"`, `diff <slug>`, `ready <slug> <commit>`, `accept <slug> <commit>`, `reject <slug>`, `keep <slug> "<request>"` or `list`; `--help` describes them.

`refused:`, `left:` and `error:` lines say what happened and what to do: show them to the user as they are, follow them, and never do the script's job by hand.

- **If `${CLAUDE_PLUGIN_ROOT}` is empty, the plugin root is the folder two levels above this SKILL.md.** Set `CLAUDE_PLUGIN_ROOT` to that absolute path before running a script.
- **REQUIREMENTS,** when there is one, is read only by grep, never whole.
- **Free-text answers:** on `/huh`, `/wait-what` or `?`, follow `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Free-text answers.
- **A kept tweak:** `list`, then `diff <slug>`, rerun the tests in its worktree, and continue from step 3. Its `request:` line is what was asked and why; without one, read the branch's commit messages and ask for the why if a requirement changes. A `rewritten:` line comes first. Its earlier agent may be gone: brief a new one.

## Process

### 1. Start

Find the code the request touches. With a `docs/REQUIREMENTS.md`, grep the capability headings (`grep -nE '^#{2,3} |^### [RN][0-9]+' docs/REQUIREMENTS.md`), then the likely rows (`grep -nE '^\| R2\.[0-9]+ \|' docs/REQUIREMENTS.md` for R2). Run `git status --porcelain -uall`.

Don't wait for a go-ahead: ask before coding only in these four cases, and change nothing until answered:

- **The request can be read more than one way:** give the readings and let the user pick.
- **It is clearly too big** for a quick change (a whole subsystem, several new capabilities, design choices that need planning): say why and let the user choose between a tweak anyway and the full planning flow (`/budhilthijm-skills:grill-requirements`, then `to-plan`, `to-phase-doc`, `to-tasks`, `implement-phase`). When in doubt, it isn't too big. A smaller first step you offer is labelled `AI-generated suggestion:`.
- **A potential conflict with a row** (the change alters what it says, or could contradict it): give the row's ID, its text and criterion, and what differs; ask whether to go ahead (accepting then rewords it), adjust the request, or stop. A fix that brings code back to its row, or an addition no row contradicts: no conflict means no question.
- **A file the change needs has uncommitted changes** (untracked counts, and so do the docs that accepting would write): name it and say its uncommitted edits won't be in the branch. The user can go ahead from the last commit (merging over those edits is refused until they're committed), or stop and commit them first.

Then run `start "<a few words>"` from the project folder. It prints the slug, the worktree, its `docs:` folder (`<docs>` below), any `uncommitted:` files and any `note:` (what isn't covered: pass it on).

Done when the branch and worktree exist, or the user stopped.

### 2. Build

**Start one agent to write the change** (the Agent tool, `run_in_background: false`): it is `tweak's writer` in `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Agent models, so follow that section's passing the model rule. Brief it:

> Make one code change in the worktree `<worktree>` (branch `tweak/<slug>`): <the change, with the new requirement wording if agreed>. Expected files: <files>. Work only there: `cd` into it in every command, use paths under it, and touch nothing outside it. When behaviour changes, add or update a test. Run the project's tests (<command, if known>) against the worktree's code, and fix your change if they fail. With no tests, set up no framework and say so. If the tests can't run because untracked dependencies or ignored files such as `.env` are missing, say which; copy no ignored file and install nothing. The pack's files in `<docs>` (REQUIREMENTS, HISTORY, GLOSSARY, PLAN and `phases/`): don't read them beyond this brief, and edit none of them, except to resolve a merge conflict you are sent. Anything else under `docs/` is code. Then commit your change there, adding files by name, with no Claude author, `Co-Authored-By` or "Generated with" lines (the attribution check flags them) and no `--no-verify`. Leave `git status --ignored` there as you found it: delete only what your own runs created. Don't switch branches, merge or push. If the change is far bigger than this brief, stop, leave your edits uncommitted and say why. Reply with the test command and its result (failure output included), the files changed and the commit, or why you stopped.

Anything further goes to that same agent (SendMessage); only if it can't be reached, a new one with the same brief. Then, by its reply:

- **Missing dependencies or ignored files:** ask the user; copy or install into the worktree only, and not without the user's yes.
- **Too big:** show why and ask as in step 1, with reject as a further option.
- **It needs a file in a submodule or an ignored file:** tweak doesn't cover it; tell the user what to change there.

Done when the change is committed on the branch, or the user chose otherwise.

### 3. Check and summarize

Run `diff <slug>`. A `claude marks:` or `worktree uncommitted:` line goes back to the agent first. Check the diff yourself:

- **Against the request:** is everything asked for there, and is any file or behaviour extra (even when a project instruction called for it)? What the request needs to work isn't extra: input checks, error messages, a test for the change.
- **Against the requirements** (when there are any): grep the rows of every capability the diff touches and compare what the code now does.

Something missing: send the same agent to finish it, then check again. A `checkout uncommitted:` file that `git status` didn't show in step 1 is named to the user; leave it alone. After any test run of yours in the worktree, delete what that run created, ignored output included.

A `rewritten:` line means their branch was rewritten since the tweak started: say so in plain words right after the block, with the choices the line gives. Each `worktree ignored:` path is deleted by accept or reject: name it in the reply.

For a changed or new requirement, draft the wording for what the code now does, criterion included, and preview it with amend's scripts (neither writes; the dry run needs some `--why`):

```bash
A="${CLAUDE_PLUGIN_ROOT}/skills/amend/scripts"
python3 "$A/amend.py" --docs <docs> <--change <ID> "<text>", or an addition flag> --why "<why>" --dry-run
python3 "$A/propagate.py" --docs <docs> --ids <ID>[,<ID>...]
```

The second is for a reword only: it lists what would be flagged (`stale`) or edited (`update`). A new row or capability flags nothing.

Then reply. Its first line is `Asked:`, in this exact block: no sentence, heading or greeting comes before it.

```text
Asked:        <the request in a few words>
Changed:      <files>
Extra:        <what wasn't asked for, or none>
Requirements: <untouched | changed: IDs | new: capability or ID | conflicts with: IDs>
```

`conflicts with:` is a row the code contradicts that the user hasn't yet agreed to reword. Below the block give, in this order:

- what is different now, in a few plain sentences;
- the test command and its result, or that there are none or they couldn't run;
- each changed or new requirement, its drafted wording shown as `${CLAUDE_PLUGIN_ROOT}/skills/amend/SKILL.md` § Showing drafted wording sets out, label included;
- every doc that accepting will change: REQUIREMENTS and HISTORY, GLOSSARY for a new term, and for a reword each phase doc, task file and PLAN that propagate listed;
- the diff in a `diff` code block, as printed (the user can't see your tool output). Over about 200 lines, give the changed files and the `git diff` command instead; give that command (the `command:` line) every time.

Say that nothing is on their branch yet, and, when an uncommitted file bears on the change, that it isn't in the tweak.

Done when that reply is written.

### 4. The final say

Ask every time (with `AskUserQuestion` if it's available), even when everything looks right. Nothing reaches the user's branch before they accept.

- **accept:** merge it, docs included. With a conflict, accept means rewording the row as shown. It also approves the drafted wording and the docs named.
- **adjust:** they say how; the same agent changes it on the same branch, then back to step 3.
- **keep the branch for later:** nothing is merged.
- **reject:** the branch and worktree are removed.

With a `rewritten:` line there is no accept or adjust: the choices are redo, keep or reject.

When tests fail or couldn't run, say so in the question and don't recommend accept (D69). The why of a requirement change is the user's: take it from their request, and if it gives none, ask with this question.

Done when the user has picked.

### 5. Accept, keep or reject

**Accept,** in this order:

1. `ready <slug> <commit>`, with the commit `diff` showed, and `--docs` when a requirement changed or is new. It may merge the user's new commits into the tweak: then rerun the tests in the worktree, and if they fail or it says `differs: yes`, go back to step 3. Keep the commit its `ready:` line prints.
2. The docs, on the tweak's branch. With no `REQUIREMENTS.md` in `<docs>`, or no requirement changed, write none and say so. When `docs written:` names commits, they are there: never add a row twice, and reword the row only if the approved words changed. Otherwise run amend (the Skill tool, `budhilthijm-skills:amend`, or follow its SKILL.md), telling it tweak runs it with `--docs <docs>`, so its § When tweak runs amend applies. A new row that takes a later ID than shown is reported, not asked again. Then tag each row (D64):

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/update-status/scripts/update_status.py" --docs <docs> --row <ID> --status <verified|built>
```

`verified` (`✅`) only when that row's acceptance check ran on the finished code and passed, else `built` (`🔵`). Don't edit PLAN for a new row (D64). Commit the changed docs by name, with no Claude marks.

3. `accept <slug> <commit>`, with the `ready:` commit, and `--discard` for each ignored path the user was told of at the final say. Report the merge and each doc changed. On a refusal the branch is kept; once the user has done what it says, repeat from the step it names.

**Keep.** Run `keep <slug> "<the request, any adjustments, and the user's why>"`, so a new window can pick it up. Name the branch, its worktree and commit, and say: run `/budhilthijm-skills:tweak pick up tweak/<slug>`. Its docs are written when it is accepted.

**Reject.** Run `reject <slug>`, with `--discard` only for paths the user has been told of. Give the printed commit and its `recover:` command.

Done when the user knows what happened to the branch, their checkout and the docs.
