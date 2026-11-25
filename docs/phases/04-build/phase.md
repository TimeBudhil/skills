# Phase 04: Build

_Written 2026-11-25 · closes R7, R13, R14 · checks N3.2, N6.1 · decisions D2, D10, D11, D18 · blocked by: 02, 03 · status `🟡`_

## Problem Statement

Once a phase has task files, nothing in the pack builds them. Today I use Matt Pocock's implement-spec. It depends on his separately installed tdd and code-review skills, reads a spec and tickets from a tracker, and knows nothing about claims, R-id tags or archiving. Running several windows on the same phase risks two of them building the same task. And when a phase finishes, nothing records what was done or clears the finished folder out.

## Solution

**implement-phase** builds a whole phase or a chosen subset of its tasks. It works only the frontier (tasks whose blockers are all ✅). It claims each task through update-status before starting, so parallel windows never collide. It builds each task with the pack's own **tdd** skill, reviews the result with the pack's own **review-phase** skill, and updates status as each task finishes. When the phase is done, it writes the phase's summary to HISTORY first, then deletes the phase folder. The pack depends on no outside skill.

## User Stories

1. As the author, I want `/implement-phase 03` to build every ready task of phase 03, so that one window can take a whole phase (R7.1).
2. As the author, I want `/implement-phase 03 02,04` to build only those tasks, so that I can split a phase across windows (R7.1).
3. As the author, I want implement-phase to work only frontier tasks, so that nothing starts before its blockers are ✅ (R7.2).
4. As the author, I want each task claimed through update-status (in progress + branch) before work starts, so that another window skips it (R7.2, D10).
5. As the author, I want a window to skip tasks another window has claimed and tell me, so that I know why a task wasn't taken.
6. As the author, I want a stale claim (branch gone or no recent commits) reported to me rather than silently taken over, so that I decide whether it's dead.
7. As the author, I want implement-phase to keep going as the frontier opens up, so that a whole-phase run finishes the phase without restarts.
8. As the author, I want independent frontier tasks built concurrently by implementer subagents in their own worktrees, so that a whole-phase run is fast.
9. As the author, I want each task built test-first through the pack's tdd skill, so that every task lands with tests that failed before it (R13.1).
10. As the author, I want tdd to work at the seam the phase doc names, testing behaviour not implementation, so that tests survive refactors.
11. As the author, I want each task's acceptance checklist ticked only when its check actually passes, so that 🔵 or ✅ means something.
12. As the author, I want a task marked 🔵 when it's built but its check can't run here (for example, it needs a service this machine lacks), and ✅ only when verified, so that status stays honest.
13. As the author, I want work merged onto a phase integration branch, so that the phase lands as one reviewable unit.
14. As the author, I want each implementer to rebase or merge from the integration branch before reporting done, so that merges stay clean.
15. As the author, I want review-phase run on the integration branch when the tasks are done, so that the phase is checked against its phase doc, its tasks, its R rows and the code standards (R14.1).
16. As the author, I want review findings to name the file and the R-id or task each one breaks, so that fixes are targeted.
17. As the author, I want review fixes made in one pass and the review re-run, so that the phase finishes clean.
18. As the author, I want update-status run as each task finishes, so that task, R and phase tags are current at all times (R7.4).
19. As the author, I want the phase archived when update-status reports it done, so that finished folders don't pile up (R7.5).
20. As the author, I want the HISTORY summary (R-ids closed, decisions made, notable choices, branch) written before the folder is deleted, so that a failed archive never loses the record (N6.1).
21. As the author, I want implement-phase to commit only on feature or integration branches and never to the default branch, so that I review before merging.
22. As the author, I want worktrees cleaned up at the end, so that the machine doesn't fill with stale checkouts.
23. As the author, I want implement-phase to run with only this pack installed, so that it's portable (R7.3, N3.2).
24. As the author, I want the run to end with the update-jumppoint offer, so that the next window starts from the right place.
25. As the author, I want implement-phase to tell me when a task needs a decision that isn't recorded, rather than guessing, so that decisions still flow through D-ids.

## Implementation Decisions

- **implement-phase is adapted from Pocock's implement-spec (MIT):**
  - **Kept:** the task graph and frontier, context pointers instead of copied text in subagent briefs, background implementer subagents in their own worktrees, a merger step, the integration branch, review at the end, and worktree cleanup.
  - **Replaced:** tracker reads (the input is the phase folder) and external tdd/code-review (the pack's own skills).
  - **Added:** claims through update-status, a task-subset argument, the 🔵/✅ distinction, and archiving.
- **Arguments:** phase number, then an optional comma list of task numbers. With no list, the target is every task in the phase. Either way, only frontier tasks are started.
- **Claim protocol:**
  - claim → build → report → update-status to 🔵 or ✅.
  - A refused claim means skip that task.
  - Stale claims are reported to the user, never taken over automatically.
- **Integration branch:** one per phase, named from the phase slug. Implementers branch from it and merge back through the merger step. The author merges the integration branch into the default branch.
- **tdd skill (R13), recreated from Pocock's tdd (MIT):** red → green → refactor at the seam the phase doc names; behaviour-level tests; one task per invocation. Callable on its own too.
- **review-phase skill (R14), recreated from Pocock's code-review (MIT):** reviews the integration branch since it split off. It checks two things: spec (phase doc, tasks, R rows and their acceptance criteria) and standards (the project's documented conventions). Each finding cites a file and an R-id or task. Callable on its own too. Named to avoid the built-in `/code-review` (D18).
- **Archive:** append the HISTORY entry from the shared archive rule, confirm it's written, then delete the phase folder in the same commit. The PLAN row collapses to one line through update-status and to-plan's rules.
- **Recreated as-is first.** Improving tdd and review-phase is S5.

## Testing Decisions

- **Same seam:** run the skill on a fixture, check the docs (and here also the branches) it leaves.
- **Fixtures:** a small fixture project with a two-lane phase (two independent tasks and one task blocked by both); and this repo's phase 05, produced by phase 03's skills.
- **Checks:**
  - **Parallel claims:** two windows started on the same phase never build the same task.
  - **Ordering:** the blocked task starts only after both blockers are ✅.
  - **tdd:** every task commit has a test that fails on the parent commit.
  - **review-phase:** a planted spec violation (a skipped acceptance item) is reported with its R-id.
  - **Archive:** the HISTORY entry exists, the folder is gone, and PLAN shows the phase on one line.
  - **Portability:** the run succeeds with only this plugin enabled (N3.2).
- **Acceptance for the phase:** implement-phase builds this repo's phase 05 tasks in at least two parallel windows without a collision (PLAN "done when").
- **Prior art:** the example repo's spec branch, which merged parallel task branches (t01, t02, t05) into one integration branch; the same shape, run by hand.

## Out of Scope

- Changing requirements mid-phase (amend, phase 05).
- Better tdd and review-phase behaviour (S5).
- End-to-end screenshot tests (S9).
- Pull-request creation and CI watching. The author merges the integration branch.

## Further Notes

- The pack's own default-branch rule (commit only on feature or integration branches) matches how the author already works in the example repo.
