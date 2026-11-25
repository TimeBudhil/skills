# Phase 05: Change and migration

_Written 2026-11-25 · closes R11, R12 · checks N1.2, N2.3, N4.1, N5.1 · decisions D4, D15, D19 · blocked by: 04 · status `⬜`_

## Problem Statement

Requirements and decisions change while a project is under way. Today a change means editing REQUIREMENTS by hand and hoping the plan, phase docs and tasks get updated too. The old wording and the reason for the change get lost, and phases that were already started quietly drift from what's now required. Projects that predate the pack (like japanese-dictionary-services, with its `written_reports/` folder, decisions table in PLAN and CONTEXT.md) can't use the pack at all until their docs are moved by hand into the standard set.

## Solution

**amend** changes a requirement or decision in place and keeps its ID. It appends the old text and the reason to HISTORY, then walks the chain: unstarted phases and tasks that depend on the change are updated, and started ones are flagged stale for the user to decide. **restructure** moves a project's existing docs into the standard set. Anything that fits nowhere goes to HISTORY, so nothing is lost. It adds one line to the project's CLAUDE.md pointing at JUMPPOINT, asks whether to follow up with grill-requirements in gap-fill or full mode, and runs it. The pilot runs restructure on a copy of japanese-dictionary-services, then the pack's end-to-end checks.

## User Stories

1. As the author, I want to run amend with an ID and the change I want, so that a requirement or decision is updated in one step (R11.1).
2. As the author, I want the changed row to keep its ID, so that every reference to it stays valid.
3. As the author, I want to move an item between buckets (for example, Stretch to In-Scope) through amend, with a new ID in its new bucket and the old ID retired with a pointer, so that the ID scheme stays consistent.
4. As the author, I want amend to append one HISTORY entry with the old text, the new text and the why, so that the change is recoverable (R11.2).
5. As the author, I want amend to ask me for the why when I don't give one, so that HISTORY never records a change without a reason.
6. As the author, I want amend to list every phase and task that references the changed ID, so that I see the blast radius before anything moves (R11.3).
7. As the author, I want unstarted phases and tasks updated to match the change, so that future work builds the new requirement.
8. As the author, I want started or claimed phases and tasks flagged stale rather than rewritten, so that work in flight is never changed under a running window.
9. As the author, I want a stale flag to say which ID changed and point to the HISTORY entry, so that whoever resumes knows what to reconcile.
10. As the author, I want amend to re-run to-plan's rules when a change adds or removes R-ids, so that every In-Scope R-id stays in exactly one phase.
11. As the author, I want amend to add new terms to GLOSSARY when the change introduces them, so that vocabulary stays consistent.
12. As the author, I want amend to read HISTORY only to append, never whole, so that amending stays cheap (N1.2).
13. As the author, I want amend to end with the update-jumppoint offer, so that JUMPPOINT reflects the change.
14. As the author, I want to run restructure on a project with existing docs, so that it can adopt the pack (R12.1).
15. As the author, I want restructure to map each source section to a doc in the standard set and show me the mapping before moving anything, so that I can correct it.
16. As the author, I want sections that fit nowhere to go to HISTORY, so that nothing is dropped (R12.1).
17. As the author, I want an existing decisions table turned into one-line D-ids in REQUIREMENTS, with their reasoning moved to HISTORY, so that decisions follow D4.
18. As the author, I want existing glossary content extracted into GLOSSARY.md, and the rest of a CONTEXT-style doc placed or archived, so that X5 holds.
19. As the author, I want existing IDs kept where they fit the scheme, and a mapping table of old to new IDs in HISTORY where they don't, so that old commits stay traceable.
20. As the author, I want restructure to add one line to the project's CLAUDE.md telling sessions to read `docs/JUMPPOINT.md` first, added once and not duplicated on re-runs, so that sessions find the entry point (R12.4, D15).
21. As the author, I want restructure to ask whether to run grill-requirements in gap-fill or full mode, then run it, so that the migrated docs are made consistent (R12.2).
22. As the author, I want restructure to work on a copy during the pilot and never touch the real japanese-dictionary-services repo, so that my real project is safe (R12.3).
23. As the author, I want the pilot to finish with the fresh-window test, so that resumability is proven on a real project (N4.1).
24. As the author, I want the pilot to show that grepping an R-id finds its row, its phase, its tasks and its status, so that traceability is proven (N5.1).
25. As the author, I want two grill-requirements runs on the same input to produce the same structure, so that run consistency is proven (N2.3).

## Implementation Decisions

- **amend:**
  - **Input:** an ID and a change description. It may take several IDs in one run when they change together.
  - **Process:** read the target rows by grep → confirm the new wording with the user → write REQUIREMENTS → append HISTORY → find references (grep for the ID across PLAN and phase folders) → update unstarted items, flag started ones → apply to-plan's coverage rule if R-ids were added or removed.
  - **Stale flag:** a line at the top of the affected phase doc or task file naming the ID and the HISTORY entry date. update-status does not clear it; the user or the next implement-phase run does, after reconciling.
  - **Bucket moves:** new ID in the target bucket, old ID retired with "moved to <new ID>". IDs are never reused.
- **restructure:**
  - **Process:** inventory source docs → propose a section-to-doc mapping → user approves → write the standard set from the shared templates → archive the leftovers to HISTORY → add the CLAUDE.md line → ask the grill-requirements mode → run it.
  - **Scope:** it changes only docs, never code. It moves content, but doesn't rewrite it beyond fitting the templates; grill-requirements makes it consistent afterwards.
  - **Existing phases or specs:** when present, they're mapped to phase folders if active, or archived to HISTORY if done.
  - **Re-runs:** detects an existing standard `docs/` and only offers the CLAUDE.md line and the grill-requirements follow-up.
- **Pilot:** copy japanese-dictionary-services to a scratch location, run restructure, then grill-requirements in gap-fill mode, then the fresh-window test, the R-id traceability grep, and a second grill-requirements run on the same input for the structure comparison.

## Testing Decisions

- **Same seam:** run the skill on a fixture, check the docs it leaves.
- **Fixtures:** a scratch copy of this repo's docs with one phase started and one unstarted, for amend; a copy of japanese-dictionary-services, for restructure.
- **Checks:**
  - **amend:** the changed row keeps its ID; one HISTORY entry exists with the old text; the unstarted phase is updated; the started phase carries a stale flag; no In-Scope R-id is in zero or two phases.
  - **restructure:** every source section appears in the mapping as placed or archived; the decisions table becomes D-ids; CONTEXT.md's glossary becomes GLOSSARY.md; the CLAUDE.md line appears exactly once after two runs; the real repo is unchanged (its git status is clean).
  - **End-to-end:** N4.1, N5.1 and N2.3 on the pilot copy.
- **Prior art:** the example repo's own history of a docs restructure (its D78 and D102 moves), which is the manual version of what restructure automates.

## Out of Scope

- Broader change handling beyond single requirement or decision edits (S7).
- Migrating the real japanese-dictionary repos (the pilot works on a copy).
- Moving code during restructure.
- Small-project shortcuts (S6).

## Further Notes

- This is the last phase. When it's ✅, the main flow is complete, and Stretch items can be promoted through amend and planned with to-plan.
