# Phase 03: Phase and task docs

_Written 2026-11-25 · closes R5, R6 · checks N1.3 · decisions D2, D5, D10, D14 · blocked by: 01 · can run in parallel with 02 · status `✅`_

## Problem Statement

A phase in PLAN is a list of requirement IDs, and that isn't enough to build from. Today, to turn a phase into something buildable, I use Matt Pocock's to-spec and to-tickets. Those publish to an issue tracker in their own format, read the whole conversation rather than the docs, and don't know about R-ids, D-ids, phases or the glossary. So a spec drifts from the requirements, and the tickets can't be traced back to the rows they close.

## Solution

Two adapted skills write a phase's working docs into its folder.
- **to-phase-doc** synthesizes `docs/phases/NN-slug/phase.md` for one phase. It reads that phase's PLAN section, only the R rows and D-ids it touches, and the glossary. It uses Pocock's to-spec structure (problem, solution, user stories, implementation decisions, testing decisions, out of scope). When a needed decision is missing, it asks inline and records the answer as a new D-id.
- **to-tasks** breaks a phase doc into vertical-slice task files with blocking edges, R-ids, acceptance checklists and a status, after you approve the breakdown. Tasks with no shared blockers can run in parallel.

## User Stories

1. As the author, I want to run to-phase-doc with a phase number, so that the phase gets a buildable spec (R5.1).
2. As the author, I want to-phase-doc to write `docs/phases/NN-slug/phase.md` using the slug from PLAN, so that folder and plan always match.
3. As the author, I want the phase doc to name every R-id, N-id and D-id it covers in its header, so that it traces back to REQUIREMENTS (N5.1).
4. As the author, I want to-phase-doc to read only its phase's R rows and the D-ids they touch, not all of REQUIREMENTS, so that writing a spec stays cheap (R5.2, N1.3).
5. As the author, I want the phase doc to use GLOSSARY terms, so that the vocabulary is consistent across phases.
6. As the author, I want the phase doc to follow the shared phase template (problem, solution, user stories, implementation decisions, testing decisions, out of scope, further notes), so that every phase reads the same way.
7. As the author, I want a long, specific user-story list in each phase doc, so that tasks have the full behaviour to slice from.
8. As the author, I want implementation decisions without file paths or code, except snippets a prototype produced, so that the doc doesn't go stale.
9. As the author, I want to-phase-doc to propose the test seams and check them with me before writing, so that testing matches my expectations.
10. As the author, I want to-phase-doc to ask me inline when a needed decision is missing, so that the phase isn't written on a guess (D14).
11. As the author, I want each inline answer saved as a new D-id in REQUIREMENTS with its why in HISTORY, so that decisions never live only in a phase doc (R5.3).
12. As the author, I want no phase doc to name a decision that isn't a D-id, so that every decision is findable in one place.
13. As the author, I want to-phase-doc to refuse a phase that's done, and warn on a phase already started, so that it doesn't overwrite work in flight.
14. As the author, I want to-phase-doc to write several phase docs in one run when I ask, so that I can spec a whole plan at once.
15. As the author, I want to run to-tasks on a phase, so that its doc becomes concrete tasks (R6.1).
16. As the author, I want each task file to state what to build, blocked-by, R-ids, an acceptance checklist and a status, so that a task is self-contained.
17. As the author, I want every R-id of the phase covered by at least one task, so that the phase can't finish with a gap (R6.1).
18. As the author, I want tasks to be vertical slices, each sized for one fresh context window and each verifiable on its own, so that any window can take one (R6.2).
19. As the author, I want wide mechanical refactors sequenced as expand, migrate in batches, contract, so that the build stays green throughout.
20. As the author, I want blocking edges kept minimal, so that as many tasks as possible can run in parallel windows.
21. As the author, I want to see the proposed breakdown (title, blocked by, what it delivers) and approve it before any file is written, so that I control the granularity (R6.3).
22. As the author, I want task files numbered in dependency order, blockers first, so that a linear chain reads top to bottom.
23. As the author, I want every new task to start in the ready status, so that update-status and implement-phase can claim it.
24. As the author, I want to-tasks to offer update-jumppoint at the end, so that JUMPPOINT links the new tasks.

## Implementation Decisions

- **to-phase-doc is adapted from Pocock's to-spec (MIT):**
  - **Kept:** the section structure, synthesis without an interview for what's already decided, the seam check, and the no-paths-or-code rule with its prototype exception.
  - **Replaced:** tracker publishing (the output is the phase doc file) and conversation-only input (the input is the phase's PLAN section, its R and D rows by grep, GLOSSARY, and the codebase).
  - **Added:** inline questions for missing decisions (D14), recorded through the same D-id and HISTORY rules grill-requirements uses.
- **Missing decision:** a decision is missing when an implementation choice the user stories need isn't settled by a D-id, a requirement, or the existing code. to-phase-doc asks with a recommended option, then appends the D-id and its HISTORY entry before writing the phase doc.
- **to-tasks is adapted from Pocock's to-tickets (MIT):**
  - **Kept:** tracer-bullet vertical slices, blocking edges, the wide-refactor expand-contract exception, the "quiz the user" step, and the frontier concept.
  - **Replaced:** tracker publishing (the output is one task file per task in the phase's tasks folder, from the shared task template).
- **Task file fields:** title, what to build, blocked by (task numbers or "none"), R-ids (and N-ids) covered, acceptance checklist, status line.
  - The status line is written by update-status only (phase 02). to-tasks writes it once, as ready.
  - The acceptance checklist reuses the R rows' acceptance criteria where they apply, by reference, not copy.
- **Re-runs:**
  - **to-tasks:** never touches a claimed or finished task; new tasks take the next free number.
  - **to-phase-doc:** asks before rewriting a phase doc whose tasks exist.
- **Ends with** the update-jumppoint offer protocol from the shared conventions.
- The pack's own phases 04 and 05 are the first real inputs. Their phase docs were written by hand (in this folder set) and serve as the comparison fixtures.

## Testing Decisions

- **Seam:** run the skill on a fixture, check the docs it leaves.
- **Fixtures:** a scratch copy of this repo's docs, with phases 04 and 05's hand-written phase docs moved aside for comparison.
- **Checks:**
  - **to-phase-doc on phase 04:** the output has every template heading; it names R7, R13, R14 and the right N/D-ids; the transcript shows grep or section reads of REQUIREMENTS only (N1.3).
  - **Missing-decision path:** remove one D-id from the fixture and confirm to-phase-doc asks, then writes the D-id and a HISTORY entry.
  - **to-tasks:** every phase R-id is covered by at least one task; no task blocks on a task that doesn't exist; no files appear before approval; every status is ready.
  - **Comparison:** the generated phase docs are compared with the hand-written ones. Differences in structure point to a fix in the template or the skill.
- **Acceptance for the phase:** to-phase-doc and to-tasks produce `phases/04-build/` for this repo (PLAN "done when").
- **Prior art:** this repo's hand-written phase docs; the example repo's spec and issues folder (a working instance of the same shapes).

## Out of Scope

- Moving task status after creation (update-status, phase 02).
- Implementing tasks (phase 04).
- Remote trackers (X1).
- Research notes linked from tasks (S1).

## Further Notes

- This phase and phase 02 share only the phase 01 templates. If either needs a template change, make it in the shared template and tell the other window.
