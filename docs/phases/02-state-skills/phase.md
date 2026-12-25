# Phase 02: State skills

_Written 2026-11-25 · closes R4, R8, R9, R10 · checks N1.1, N1.4, N1.5, N6.2 · decisions D5–D8, D10, D17 · blocked by: 01 · can run in parallel with 03 · status `🔵`_

**Stale:** R4.1 changed, see HISTORY entry "2026-12-24: Amended R4.1, R23.1, R23.2, R23.5, R24.1, D53, D55, D64 (R4.1, R23.1, R23.2, R23.5, R24.1, D53, D55, D64)". Reconcile this doc with it, then delete this line.

## Problem Statement

After grill-requirements there's no way to turn requirements into an ordered, executable plan. There's also nothing that tells a new session where things stand. Today that takes a hand-written handoff doc in every new window, and the next session has to re-read large files to find its place. Progress marks (requirement tags, task status, phase status) would be set by hand and drift. And when several implementation windows run at once, nothing keeps them from picking up the same work.

## Solution

Four small skills take over the project's state, each with one job:
- **to-plan** groups requirement IDs into ordered phases with dependencies and writes PLAN.md.
- **update-status** is the only thing that moves progress marks: task status (including the claim), requirement tags and phase status.
- **update-jumppoint** creates or rewrites JUMPPOINT.md, the read-first file. Each writing skill offers it as its last step and, on a yes, runs it in a subagent.
- **gather-jumppoint** is how a fresh window starts. It reads JUMPPOINT and then only what that file links to.

## User Stories

1. As the author, I want to run to-plan after grill-requirements, so that requirements become an ordered sequence of phases (R4.1).
2. As the author, I want each phase to list the R-ids it closes and nothing else, so that PLAN never duplicates task text (D5).
3. As the author, I want every In-Scope R-id in exactly one phase, so that nothing is missed or built twice (R4.1).
4. As the author, I want each phase to list the N-ids it checks, so that non-functional bars get verified somewhere specific.
5. As the author, I want to-plan to define phase boundaries and say why each phase sits where it does, so that I can challenge the order.
6. As the author, I want each phase to say which phases block it or "none", so that I can see what can run in parallel (R4.2).
7. As the author, I want each phase to have a one-line "done when", so that a phase's end is observable.
8. As the author, I want to-plan to show me the proposed phases and wait for my approval before writing, so that I own the order.
9. As the author, I want a re-run of to-plan after a requirements change to keep the numbers and contents of started and done phases, so that work in flight isn't renumbered (R4.3).
10. As the author, I want to-plan to read only IDs and titles from REQUIREMENTS, so that planning doesn't load every acceptance criterion (N1.3).
11. As the author, I want PLAN.md at or under 150 lines, with done phases collapsed to one line, so that reading the current phase stays cheap (N1.5, D17).
12. As implement-phase, I want to call update-status to claim a task (in progress + branch), so that another window skips it (R8.1, D10).
13. As the author, I want a claim to record the branch name, so that a stale claim from a crashed session can be spotted and released.
14. As implement-phase, I want update-status to move a task to 🔵 or ✅ when it finishes, so that task files show real progress.
15. As the author, I want a requirement row's tag set from the lowest status among the tasks that cover it, so that a row is never marked done early (R8.2).
16. As the author, I want a phase in PLAN to flip to done only when every one of its tasks is ✅, so that archiving can't happen too early (R8.3).
17. As the author, I want update-status never to touch JUMPPOINT, so that each file has one owner (R8.4).
18. As the author, I want update-status to also work by hand, so that I can fix a wrong mark without editing tags.
19. As the author, I want update-jumppoint to write JUMPPOINT with read/update rules, a doc index, the next phase with links to its phase doc and R-ids, and the open questions that block it (R9.1).
20. As the author, I want each writing skill to ask me before running update-jumppoint as its last step, so that it never runs unexpectedly (R9.2, N6.2).
21. As the author, I want update-jumppoint to run in a subagent, so that the main session's context isn't spent on it (N1.4).
22. As the author, I want to run update-jumppoint by hand, so that I can refresh JUMPPOINT anytime (R9.3).
23. As the author, I want JUMPPOINT at or under 100 lines, so that reading it every session is cheap (N1.1).
24. As the author, I want every link in JUMPPOINT to resolve, so that a fresh session never follows a dead pointer.
25. As the author, I want to open a new window, run gather-jumppoint, and have Claude tell me the next phase, its open tasks and their R-ids, so that I never write a handoff (R10.1).
26. As the author, I want gather-jumppoint to read only JUMPPOINT and the files and IDs it links, so that starting a session is cheap.
27. As the author, I want gather-jumppoint to be read-only, so that starting a session never changes the docs.
28. As the author, I want gather-jumppoint to end by suggesting the exact next command (for example, implement-phase on a phase), so that I can act immediately.

## Implementation Decisions

- **to-plan:**
  - **Reads:** REQUIREMENTS (IDs, titles, Decisions, Open Questions), the current PLAN if there is one, the PLAN template.
  - **Process:** propose phases → user approves → write PLAN.
  - **Ordering heuristic:** foundations and shared formats first, then whatever unblocks the most; phases that can run in parallel go together. An open O-id that blocks a phase is listed against it.
  - **Re-run:** started and done phases are frozen. Only unstarted phases may be re-ordered or re-cut, and new phases take the next free number.
- **update-status:**
  - **Arguments:** a task reference (phase NN + task NN) and a new status. Branch name with a claim.
  - **Writes:** the task file's status line, the R/N tags its task covers (recomputed across every task naming that ID), and the phase row in PLAN.
  - **Phase done:** when every task in a phase is ✅, it reports "phase NN ready to archive" for its caller. It doesn't archive itself (archiving is implement-phase's job, R7.5).
- **Status order:** ready < in progress < 🔵 < ✅. A row's tag is the minimum over its tasks. A row no task covers stays as it is.
- **update-jumppoint:**
  - **Reads:** PLAN (phase table + current phase), REQUIREMENTS Open Questions, the list of phase folders, the JUMPPOINT template.
  - **Read/update rules:** come from the shared conventions file, not invented per run.
  - **Output:** a rewrite of the whole file, not an append.
- **Offer protocol:** every writing skill's last step asks "update JUMPPOINT now?". On yes, it starts a subagent with a one-line brief that runs update-jumppoint and returns a one-line result. The protocol text lives once in the shared conventions, and each skill points to it.
- **gather-jumppoint:**
  - **Reads:** JUMPPOINT, the linked phase doc, its task files' status lines, and the R rows they name, by grep.
  - **Output:** a short brief in chat: phase, frontier tasks, blocked tasks, open questions, suggested next command. Writes nothing.
- **Ownership:**
  - **PLAN:** to-plan writes the structure; update-status writes only the status column.
  - **JUMPPOINT:** only update-jumppoint writes it.
- **Bootstrap:** this repo's hand-written PLAN.md and JUMPPOINT.md are the acceptance fixtures. to-plan should reproduce this PLAN's shape from REQUIREMENTS, and update-jumppoint should produce an equivalent JUMPPOINT.

## Testing Decisions

- **Seam:** run the skill on a fixture, check the docs it leaves.
- **Fixtures:** this repo's own docs (copied to a scratch folder), and a small fixture project after a grill-requirements run.
- **Checks:**
  - **to-plan:** every In-Scope R-id appears in exactly one phase; started phases survive a re-run with a changed requirement unchanged; the line count stays within budget.
  - **update-status:** claim one task, then a second claim on it is refused; finishing every task covering an R row sets the row's tag; the phase flips only on the last ✅; JUMPPOINT is byte-identical before and after.
  - **update-jumppoint:** four sections present; every link resolves; within 100 lines; run in a subagent (the main transcript holds only the result line).
  - **gather-jumppoint:** the fresh-window test (N4.1) on the scratch copy: it names the next phase, its open tasks and their R-ids, and the transcript shows only linked files read.
- **Acceptance for the phase:** to-plan regenerates this PLAN.md from REQUIREMENTS.md, update-jumppoint writes a JUMPPOINT.md for this repo, and gather-jumppoint resumes from it (PLAN "done when").
- **Prior art:** this repo's hand-written PLAN.md and JUMPPOINT.md.

## Out of Scope

- Writing phase docs and tasks (phase 03).
- Implementing and archiving phases (phase 04).
- Change propagation after a requirement edit (amend, phase 05). to-plan's re-run rule is the only change handling here.
- A sessions table (X4). Claims live on task status.

## Further Notes

- update-status is defined here but has no real caller until phase 04. Test it by hand on fixture task files built from the phase 01 task template.
- Phase 03 can run in parallel. The two phases share only the phase 01 templates.
