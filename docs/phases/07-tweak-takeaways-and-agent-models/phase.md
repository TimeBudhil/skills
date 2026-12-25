# Phase 07: Tweak, takeaways and agent models

_Written 2026-12-24 · closes R5.4, R9.5, R9.6, R10.2, R10.3, R11.4, R11.5, R11.6, R23, R24, R25 · checks N1.1, N2.3, N4.1 · decisions D19, D20, D30, D40, D42, D47, D48, D49, D52, D53, D54, D55, D56, D57, D58, D59, D60, D61, D63, D64, D65, D66, D67, D68, D69, D70, D71, D72, D73, D74 · blocked by: 06 · status `✅`_

## Problem Statement

A small change has no home in the pack: either it goes through a grill, a plan and tasks, or the code changes and the docs fall behind. After a prototype or a long conversation, the possible features and decisions are easy to lose. Every agent runs on the session's model, so writing costs as much as reviewing. JUMPPOINT names only one way forward, and a new window can't see it until the phase is merged. Phase docs carry long user stories nobody needs, and the stretch skill repeats what amend does.

## Solution

Two new skills: `tweak` makes a quick code change on its own branch, for the user to accept or reject, and lets the docs catch up, and `get-takeaways` lists what a conversation produced. CONVENTIONS gains one table of agent models that every skill follows. amend can add queued ideas, new child rows and new capabilities. JUMPPOINT lists suggested next steps, each with its command, and gather-jumppoint can read them from a branch that isn't merged. Phase docs replace user stories with a short Behaviours list, and the stretch skill is removed.

## Behaviours

Only what the R rows don't already state.

**tweak**

- The change is made on `tweak/<slug>`, from the current branch's HEAD, in `.worktrees/tweak-<slug>`; a slug already in use gets a number (R23.3, D56).
- A request that is clearly too big for a quick change warns and lets the user tweak anyway or use the full planning flow, and nothing changes before the answer. The same question applies if the agent finds this midway, with reject as a further option (R23.2, D70).
- What the diff check finds missing goes back to the same agent; what the request needs, a test added for the change included, isn't extra (R23.5, D74).
- Uncommitted work isn't in the branch. If the change needs a file that has some (docs accepting would write count), tweak asks first: go ahead from the last commit, or stop and commit (R23.3, D68).
- A potential conflict with a row, found before the code or in the finished diff, is shown with the row's ID, its text and what differs; accepting then means rewording the row as shown. No conflict means no question (R23.4, D71).
- With a reword, the phases and tasks that would be flagged stale or updated are listed with the drafted wording (R23.4).
- The final question is asked every time: accept, adjust (same agent, same branch, then checked again), keep the branch for later, or reject. Accepting approves the drafted wording too (R23.5, D56).
- Accepting is for the commit shown, so a commit added since is refused. The tweak's branch is brought up to date with the user's branch in the worktree; a conflict changes nothing and names the files, and new commits mean the tests run again, with the final say repeated if they fail or the change now differs (R23.3, D56).
- The docs are written after that, on the tweak's branch, once: a branch that already wrote them says so. The user's branch is only fast-forwarded, and only the pack's docs (REQUIREMENTS, HISTORY, GLOSSARY, PLAN, phases) may have been added since the commit shown (R23.4, D56).
- It refuses, with the branch kept, after a branch switch, once the branch was rewritten (the user is told before the final say and offered a redo, keep or reject), over uncommitted, untracked or ignored files, or with uncommitted changes in the worktree (R23.3, D56).
- Every doc accepting will change is named at the final say (R23.4).
- Ignored files in the tweak's worktree are listed, and any made since the start are deleted only after the user was told (R23.3, D56).
- A kept tweak's tests run again when it is picked up (R23.3).
- Keep records what was asked and why, so a new window can pick the tweak up (R23.3, D56).
- Reject removes only a branch and worktree tweak made, prints the commit, and refuses over uncommitted changes the user hasn't been told about (R23.3, D56).
- Detached HEAD, a repository with no commits, a folder outside Git and a branch named `tweak` are refused. Submodules aren't covered, and tweak says so (R23.3).
- If the tests fail or can't run, for example for want of an ignored file, tweak says so and doesn't recommend accepting; it copies no ignored file and installs nothing without a yes (R23.3, D69).
- With no tests in the project, tweak says so, and a changed row is tagged `🔵` unless its acceptance check was run another way (R23.3, R23.4).
- With no `docs/REQUIREMENTS.md`, tweak makes the code change and says no docs were updated (R23.4).
- The why is asked for only when the request gives none (R23.4).
- tweak never offers update-jumppoint, and neither does amend when tweak runs it (R23.4). It never pushes (D56).

**get-takeaways**

- Only what was said in the conversation is listed. An item the user already rejected isn't listed as open (R24.1).
- An idea or action Claude raised and the user hasn't taken up is listed with `(AI-generated suggestion)`; once adopted it's listed without it, and unanswered it is never a decision (R24.1, D72).
- In a conversation with nothing to list, all three lists say none (R24.1).

**Agent models**

- No override line, or no REQUIREMENTS: the table's defaults apply (R25.3).
- A malformed override line is named to the user and ignored (R25.3).

**amend**

- A queued idea needs no why from the user; its HISTORY entry says it was added without investigation (R11.4).
- Adding a child to a retired or unknown capability is refused, and nothing is written (R11.5).
- A new child needs an acceptance criterion; without one it is refused (R11.5).
- A new capability needs a name, a requirement, a criterion and a why; without one nothing is written (R11.6).

**JUMPPOINT**

- The user's own text can replace every proposal; the proposals then become the alternatives, at most three (R9.5).
- When every phase is `✅`, Next still holds a main step and alternatives (R9.5).
- If JUMPPOINT isn't committed on the branch yet, the printed command comes with a note to commit it first (R9.6).
- A branch that exists only on the remote is read from its last fetched copy; gather-jumppoint never fetches (R10.3).
- An unknown branch, or one with no JUMPPOINT, is reported by name, and the skill stops (R10.3).
- A brief read from a branch says so, and says that the listed commands need that branch merged or checked out first (R10.3).
- A JUMPPOINT in the old form, with one next action, is still briefed (R10.2).

**to-phase-doc**

- When the R rows already cover every edge, Behaviours says `_None._` (R5.4).
- Phase docs already written with user stories stay as they are (R5.4).

## Implementation Decisions

- **tweak's split:** the main window asks before coding only when needed (D70), compares the request with the likely rows (D71) and makes the branch and worktree with tweak's script. One Sonnet agent then writes, tests and commits there, with no Claude marks (D63). The main window checks the branch's diff against the request and the rows (D74), summarizes it and asks for the final say (D56).
- **tweak's script:** `tweak_git.py` (`start`, `diff`, `ready`, `accept`, `reject`, `keep`, `list`) holds the safety rules. It changes the user's checkout only through accept's fast-forward, forces no merge or checkout, and marks the branches it makes in their git config.
- **tweak's docs step:** runs only after the user accepts and the branch is up to date, on the tweak's branch, so code and docs arrive together. It goes through amend: a reword, a new child or a new capability (D57). If no requirement changed, the step is skipped.
- **tweak's status tag:** tweak passes the row and its new tag to update-status, which stays the only writer of tags and rolls the capability up. This needs a way to set one row without a task (D64).
- **PLAN coverage for tweak's rows:** PLAN isn't edited. The coverage check counts a built row under any phase that lists its capability, or children of it (D64), and a capability whose live rows are all built needs no phase (D73). A row the user adds through amend by hand starts `⬜` and is placed in a phase as today.
- **amend's additions:** three new modes in its script, for a queued idea (D54), a child row and a capability with its first row (D55). Each takes the next free ID and writes HISTORY first, as its other modes do.
- **get-takeaways:** instructions only: three lists, no files, no script and no JUMPPOINT offer (D53). Claude's untaken ideas carry the AI-generated mark (D72).
- **Agent models table:** lives in CONVENTIONS and names every agent with its role, writer or reviewer. Skills point to it and don't restate the models (D19, D58). Writers: update-jumppoint, implementers, tweak's writer, review fixes, merge conflicts, to-flows. Reviewers: review-phase's two agents.
- **Override line:** `Agent models: writers <model>, reviewers <model>`, one decision line per project, last match wins (D66). It is read the way the merge-mode line is: decision lines only, never prose (D49).
- **prototype** isn't in the table: it starts no agent and stays as it is.
- **Suggested next steps:** the relay keeps its two steps (D48), but the first reply now holds 3–4 proposed steps with their commands. The calling window asks one question. The answer is the main step, and the rest are written as alternatives (D60, D67). Both relays change: the offer protocol's and implement-phase's (D30).
- **New-window command:** update-jumppoint's last line includes the exact gather-jumppoint command. In implement-phase's relay the brief names the phase branch, because the subagent works in a separate worktree (D61).
- **Reading from a branch:** gather-jumppoint reads each file from the named branch through git and leaves the checkout alone (D61). The dev flow still ends with merge, then new window (D40). The branch form is the way to look before the merge, and the new-window warning in CONVENTIONS and README says so. Building on an unmerged phase still asks to wait or stack (D42).
- **Behaviours:** the phase doc template, to-phase-doc, amend's wording and the README drop user stories (D59). to-tasks takes edge cases for its checklists from Behaviours.
- **Removing stretch:** the skill folder, its tests, its README row and update-jumppoint's mention of it go (D52). Moving an item out of Stretch stays amend's bucket move.
- **README:** a row for each new skill, and the changed purposes of amend, update-jumppoint and gather-jumppoint.

## Testing Decisions

- **Seam:** phase 06's three (D47, D65). Unit tests run the scripts and catch wrong IDs, tags and writes. Static checks read skills and templates and catch a missing or contradictory rule, but not whether Claude follows it. Headless runs on a fixture check the docs and files left behind (D20), only for tweak, get-takeaways and resuming from a branch, plus one implement-phase run for the agent models.
- **Fixtures:** throwaway projects outside the repo, made by a script as in phase 06: a small codebase with tests and a standard doc set, and a repo whose newer JUMPPOINT exists only on an unpushed local branch. An empty folder for get-takeaways.
- **Checks:**
  - R5.4: the template has Behaviours and no User Stories, and no skill, template or README text mentions user stories.
  - R9.5, N1.1: a written JUMPPOINT has one main step and 2–3 alternatives, each with a command, in at most 100 lines.
  - R9.6: the command names the branch on an unmerged branch, and none on the default branch.
  - R10.2: the brief lists every suggested step with its command.
  - R10.3, N4.1: a new window given the unpushed branch names the next phase, its open tasks and their R-ids, and the current branch and files are unchanged.
  - R11.4: one request adds one S line and one HISTORY entry.
  - R11.5: a new child takes the next free ID, no other row's text changes, and the refusals write nothing.
  - R11.6: a new capability takes the next free number, counting retired ones, and the refusals write nothing.
  - R23.1, R23.3, R23.5: a tweak changes the code through one agent started on Sonnet, on its own branch, creates no phase or task file, and leaves the checkout as it was until accept.
  - R23.2: an addition needing a new capability is built and recorded through amend; a clearly too-big request changes no file before the user chooses.
  - R23.5: the reply opens with the Asked, Changed, Extra and Requirements block and the final question is asked.
  - R23.3, D56: unit tests run tweak's script on real repositories for each of its safety rules.
  - R23.4: a rejected fix leaves the checkout, branch and docs as before; an accepted behaviour change merges its code, row, tag and one HISTORY entry together.
  - R24.1, R24.2: the reply has three lists, an unanswered Claude idea carries the mark, and no file is read or written.
  - R25.1, R25.2: every place a skill starts an agent has a row in the table and points to it.
  - R25.3: an override line changes both roles' models; a malformed one is reported and ignored.
  - R2.10, D52: the warning names the branch form in both places, and nothing in the pack refers to the stretch skill.
  - N2.3: the user has reviewed the drafts of tweak and get-takeaways.
- **Acceptance for the phase:** on a fixture project, tweak makes a small behaviour change through a Sonnet agent and updates its row, and a new window then resumes from an unmerged branch and shows every suggested next step.
- **Prior art:** the pack's unit tests for amend, update-status and implement-phase's git script; the static skill, template and conventions checks; the headless JUMPPOINT relay run and its fixture script.

## Out of Scope

- A project summary skill (X11), a gallery across prototypes (X12), and prototype on Sonnet by default (X13).
- Broader change handling in amend (S7), and better tdd and review-phase (S5).
- Changing what implement-phase, review-phase or grill-requirements do, beyond the models their agents run on and implement-phase's JUMPPOINT relay.
- Verifying the `🔵` tasks of phases 01, 02 and 04.

## Further Notes

- This doc already uses Behaviours in place of User Stories (D59), ahead of the template. The phase doc check compares headings with the template, so it fails on this file until R5.4 is built.
- R2.10 stays listed under phase 06 in PLAN, which is done, but its reworded text is built here. Its tag is `🟡` until then.
