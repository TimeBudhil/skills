# Phase 06: Skill refinements and new skills

_Written 2026-12-07 · closes R2.8–R2.10, R3.5, R4.4, R7.6–R7.9, R9.4, R15, R16, R17, R18, R19, R20, R21, R22 · checks N1.6, N6.3, N6.4, N6.5 · decisions D2, D11, D19, D20, D22–D51 · blocked by: 01, 02, 04 · status `⬜`_

## Problem Statement

The main flow works, but using it on real projects showed gaps. When a phase ended, JUMPPOINT was updated after the phase branch, so it needed a second push, CI run and merge, and a new window saw stale next steps. The git and CI rules live only inside implement-phase, where nobody reading the docs can find them. to-plan spread MVP work over several phases. The pack has no way to explore a visual identity or a flow cheaply before grilling, no doc for flows, no way to merge two doc sets in a monorepo, and no way to see the Stretch items. When a question in the CLI doesn't land, typing `/wait-what` in the free-text box does nothing. A `Co-Authored-By: Claude` trailer slipped into a project even though attribution is off.

## Solution

This phase changes the existing skills and adds seven new ones. CONVENTIONS gets the F prefix, `docs/flows/` and a Dev flow section that holds the pack's default git and CI flow. grill-requirements asks for the merge mode and the flows (handing the flows to to-flows in a subagent). to-plan asks "one phase or several?" first. implement-phase ends by committing JUMPPOINT on the phase branch, then follows the project's merge mode. update-jumppoint proposes a next step and lets the user write it. The new skills are stretch, prototype, wireframe, merge-docs, huh, to-flows and the attribution check script. They come with a VISUAL-IDENTITY template, a FLOW template and a flow INDEX template.

## User Stories

1. As a pack user, I want CONVENTIONS' ID table to have an F row (flow `F1`, step `F1.1`, unique across all flow files), so that flows are traceable like R-ids (R2.8).
2. As a pack user, I want `docs/flows/` in the standard layout, so that every project has the same place for flows (R2.8).
3. As a pack user, I want CONVENTIONS § Dev flow to list the default git and CI flow as numbered steps, so that I can find the branch rules without reading implement-phase (R2.9).
4. As a pack user whose project works differently, I want a `docs/flows/dev-<slug>.md` to override the default dev flow, so that skills follow my project's flow (R2.9).
5. As a pack user, I want § Dev flow and README to warn that a new window sees the next step only after the phase PR (with its JUMPPOINT) is merged, so that I don't open a window too early (R2.10).
6. As a pack user starting a project, I want grill-requirements to ask how a finished phase reaches main, defaulting to "by hand", so that implement-phase knows what to do at the end (R3.5).
7. As a pack user re-running grill-requirements, I want it not to ask about merge mode again when the decision already exists, so that re-runs stay short (R3.5).
8. As a pack user, I want to change the merge mode with amend like any decision, so that its history is kept (R3.5).
9. As a pack user, I want to-plan to ask "one phase or several?" before grouping, so that MVP work isn't split across phases (R4.4).
10. As a pack user answering "one", I want PLAN to hold a single phase with every In-Scope R-id, so that the MVP ships in one merge (R4.4).
11. As a pack user, I want implement-phase to always end by running update-jumppoint and committing JUMPPOINT on the phase branch, so that one merge carries code, archive and next step (R7.6).
12. As a pack user, I want implement-phase to follow the project's merge mode: stop (by hand), push and open a PR, or push, watch CI and merge on green, so that I can choose how hands-off it is (R7.7).
13. As a pack user with no merge-mode decision, I want implement-phase to behave as "by hand", so that nothing is pushed without my choice (R7.7).
14. As a pack user in the auto mode, I want a red or pending CI run to stop with the failure shown and no fix attempted, so that red CI stays mine to handle (R7.7, N6.4).
15. As a pack user, I want implement-phase to ask each time whether to wait or to stack on the blocker's branch when a blocking phase is built but not merged, so that I can keep going when I choose (R7.8).
16. As a pack user, I want parallel phases each to branch from main and merge in any order, so that independent work doesn't wait (R7.9).
17. As a pack user, I want update-jumppoint to state its proposed next step from the project's state (no phase doc yet → to-phase-doc; phase done and next not grilled → grill) and ask me to write the next step, so that JUMPPOINT says what I actually intend (R9.4).
18. As a pack user, I want the written Next to match my answer, not the proposal, when they differ (R9.4).
19. As a pack user, I want `/stretch` to list every live Stretch item with its line and "why stretch", without changing any file, so that I can see the Stretch goals (R15.1).
20. As a pack user with no live Stretch items, I want `/stretch` to say so (R15.1).
21. As a pack user, I want to pick Stretch items in `/stretch` and have each promoted by amend, so that promotion keeps the ID and HISTORY rules (R15.2).
22. As a pack user, I want `/prototype` to answer one logic or UI question with throwaway code, following Pocock's prototype, so that I can sanity-check a state model or explore a look (R16.1).
23. As a pack user doing a proof of concept, I want prototype's logic branch to be the POC flow, so that there's no separate skill to learn (R16.1).
24. As a pack user, I want logic prototypes in `prototypes/<slug>/` at the root and UI prototypes in their own gitignored prototypes folder inside the app, so that throwaway code never gets committed (R16.2).
25. As a pack user whose .gitignore lacks the prototypes folder, I want prototype to add it, so that `git status` stays clean (R16.2).
26. As a pack user, I want a prototype that settled a choice to leave a D-id plus a HISTORY line naming its folder, and one that only taught me something to leave one HISTORY line, so that the verdict is kept (R16.3).
27. As a pack user who picks a UI variant, I want prototype to offer to write or update VISUAL-IDENTITY, so that the choice is recorded (R16.4).
28. As a pack user, I want `/wireframe` to build an unstyled, low-fidelity prototype of the flows I list, for fewer tokens than prototype, so that I can find and refine flows cheaply (R17.1).
29. As a pack user with a Figma MCP connected, I want wireframes in Figma; without one, as HTML in `prototypes/<slug>/`, without failing (R17.1).
30. As a pack user, I want a wireframe run to leave in docs/ only one HISTORY line with the Figma link or folder and the flows it settled, then offer grill-requirements, so that docs stay lean (R17.2).
31. As a pack user building a front end, I want to be able to skip wireframe entirely, so that it's never a gate (R17.3).
32. As a pack user, I want a VISUAL-IDENTITY template with fixed headings and a budget, so that every visual identity reads the same and stays short (R18.1, N1.6).
33. As a pack user on a back-end-only project, I want the main flow to run without VISUAL-IDENTITY (R18.2).
34. As a pack user, I want to-phase-doc to read VISUAL-IDENTITY for phases that touch UI, and JUMPPOINT's doc index to list it when it exists (R18.3).
35. As a pack user with a monorepo, I want `/merge-docs` to merge two doc sets into one at the repo root `docs/`, so that one REQUIREMENTS covers both subprojects (R19.1).
36. As a pack user whose source set isn't in the pack's layout, I want merge-docs to run restructure on it first (R19.2).
37. As a pack user, I want merge-docs to ask which set keeps its IDs, suggesting the larger, and to move the other's IDs and phase numbers to the next free ones, so that no ID clashes (R19.3).
38. As a pack user, I want every reference in the moved docs, phases and tasks rewritten, so that no link breaks (R19.3).
39. As a pack user with a phase in flight, I want merge-docs to ask about live phases and JUMPPOINT state, then renumber them (branches included) if I say so (R19.3).
40. As a pack user, I want one HISTORY entry with the whole old-to-new map, so that any old ID can be traced (R19.4).
41. As a pack user, I want the source doc sets deleted only after that HISTORY entry is written and confirmed, so that a failed write loses nothing (R19.1, N6.3).
42. As a pack user, I want merge-docs to ask me about each GLOSSARY term the two sets define differently (R19.5).
43. As a pack user, I want `/huh` to re-pitch the last message in plain words with its context and GLOSSARY terms (R20.1).
44. As a pack user answering a question with `/huh`, `/wait-what` or `?` in the free-text box, I want the skill to explain that question again (what prompted it, each option's consequence) and ask it again, so that I can decide without guessing (R20.2).
45. As a pack user, I want a FLOW template where each flow file has an F-id and numbered F-steps naming the R or D ids they rely on (R21.1).
46. As a pack user, I want `docs/flows/INDEX.md` always written, with one line per flow or `_None._` (R21.2).
47. As a pack user, I want `/to-flows` to write or update one flow from my description, a wireframe or a prototype, together with its INDEX line (R21.3).
48. As a pack user in a grill session, I want a set of flow questions whose answers go to to-flows in a subagent, so that flows are written without loading the main context (R21.4).
49. As a pack user finishing a wireframe or prototype that settled a flow, I want to be offered to-flows (R21.5).
50. As a pack user, I want to-phase-doc to cite the F-steps that name the phase's R-ids, and JUMPPOINT's index to link INDEX.md (R21.6).
51. As a pack user, I want a script that flags commits with a Claude/Anthropic author or committer, a Claude Co-Authored-By trailer, or a "Generated with Claude Code" line (R22.1).
52. As a pack user, I want to run that script anytime, and implement-phase to call it on the phase branch before pushing in the push modes (R22.2).
53. As a pack user, I want flagged unpushed commits cleaned (trailer and line dropped, author and committer reset to my git identity) and pushed ones only listed, so that remote history is never rewritten (R22.3, N6.5).

## Implementation Decisions

- **CONVENTIONS:** add the F row to the ID table and `docs/flows/` to Layout (D36, D37). Add § Dev flow, written as F-style steps of the default flow: phase branch from main on first claim; task branches in worktrees; land; review, fixes, archive; update-jumppoint on the phase branch; attribution script, then the merge mode; the user merges and opens a new window (D39, D40, D43, D45). It names the override rule: a `docs/flows/dev-*.md` in the project replaces the steps it covers (D39). It fixes the merge-mode decision wording: `Merge mode: ` then exactly `by hand`, `push + PR` or `push + watch CI + merge`, last match wins (D49). The offer protocol gets the implement-phase exception (D30) and the two-step relay (D48). A new rule covers `/huh`, `/wait-what` and `?` free-text answers (D26).
- **Templates:** new `VISUAL-IDENTITY.md` (principles, tokens, layout, how it was picked; ≤ 60 lines), `FLOW.md` (one flow per file: F-id, kind, trigger, numbered steps naming R and D ids, end state) and `FLOWS-INDEX.md` (one line per flow or `_None._`), all in the shared `templates/` folder (D19, D34, D36). The JUMPPOINT template's doc index gains rows for flows/INDEX.md and, when present, VISUAL-IDENTITY.md.
- **grill-requirements:** a merge-mode question, asked only when no merge-mode decision exists (D24, D49). A step with designated flow questions; its answers go in a brief to one to-flows subagent, run the way the offer protocol runs update-jumppoint (D38).
- **to-plan:** the first question in step 2 is "one phase or several?"; on "one", every In-Scope R-id goes into one new phase (D31).
- **update-jumppoint:** works out a proposed next step from the project's state. In a subagent it replies with the proposal first. The calling window asks the user to write the next step, with the proposal as the suggested answer, and sends the answer back to the same subagent, which writes JUMPPOINT and replies with its one line (D23, D48). The main context still never loads JUMPPOINT (N1.4).
- **implement-phase:** after archiving, it runs update-jumppoint with the relay above, committing JUMPPOINT on the phase branch through its script, never on the default branch. This replaces the offer (D30). Then it reads the merge-mode decision and acts on it: by hand stops; the two push modes first call the attribution script on the phase branch, then push and open a PR with `gh`; the auto mode watches CI and merges only on green, and otherwise stops with the failure and attempts no fix (D24, D41, D45, N6.4). When a blocker phase is built but not on main, it asks each time: wait, or branch from the blocker's branch (D42). Parallel phases each branch from main (D43).
- **stretch:** reads only REQUIREMENTS' Stretch section by grep, lists the live S items, and hands each picked item to amend as a Stretch to In-Scope move. It writes nothing itself (D22).
- **prototype:** Pocock's prototype (SKILL, LOGIC, UI) copied under MIT with attribution in the SKILL and README NOTICE. Kept: both branches and the shared rules. Replaced: "issue" capture becomes the verdict (D33); the throwaway branch becomes the gitignored prototypes folder, at the root for logic and inside the app in its own folder with a throwaway route for UI (D32). Added: the VISUAL-IDENTITY offer after a UI pick (D34) and the to-flows offer (D38). No other changes in this phase (D27, D28).
- **wireframe:** builds greyscale boxes, labels and links between screens, with no colour, font or image styling. It uses Figma when any Figma MCP tool is available, and otherwise writes HTML to `prototypes/<slug>/` at the root (D29, D32). It leaves one HISTORY line, then offers to-flows (when a flow was settled) and grill-requirements.
- **merge-docs:** checks first and asks before acting: whether either source is in the pack's layout (if not, it offers restructure), any live phases, and each JUMPPOINT's state; the user has the final say (D51). It asks which set keeps its IDs, suggesting the larger (D50). A script renumbers the other set's R, N, S, X, D, O and F ids and phase numbers to the next free ones and rewrites every reference. It renames in-flight phase branches when the user agrees (D51). It writes the merged set to the repo root `docs/` (D35), appends one HISTORY entry with the full map (D25), confirms the entry by grep, and only then deletes the sources (N6.3). Clashing GLOSSARY terms are asked one by one.
- **huh:** adapted from Pocock's wait-what under MIT: re-pitch the last message with context, in plain words, using GLOSSARY terms (D26).
- **to-flows:** writes or updates one flow file and its INDEX line from the FLOW template. It can be run alone or in a subagent with a brief (D38). F-ids take the next free number across all flow files (D37).
- **Attribution script:** one script in the pack, runnable by hand and called by implement-phase. It flags by author, committer, trailer and "Generated with Claude Code" line (D44). It rewrites only unpushed commits, resetting identity to the user's git config, and lists pushed ones unchanged (D46, N6.5). No git hook (D45).
- **No outside skills:** every new skill runs with only this pack installed; Pocock's content is copied, not called (D2, D11, N3.2).

## Testing Decisions

- **Seam:** three, by D47. Script unit tests for the attribution script, merge-docs renumbering and the merge modes in implement-phase's script, against a fixture repo with a bare local remote and a stubbed `gh`. Static rule checks on SKILL.md files and templates for the rules each skill must state. D20 fixture runs (run one skill headless on a throwaway project and check only the docs it leaves) only where the first two can't reach: grill's merge-mode and flow questions, to-plan's question, prototype and wireframe output, update-jumppoint's relay. They catch regressions in what is written and done; they miss how well an interview reads.
- **Fixtures:** a fixture project with one finished phase (for R7.6, R7.7, R9.4); a fixture repo with a bare remote, one commit for each attribution case and a stubbed `gh` that can report green, red or pending (R22, N6.4); two small doc sets with clashing IDs, a clashing GLOSSARY term, one phase in flight and one source not in the pack's layout (R19); an empty folder (R3.5, R21.2).
- **Checks:**
  - R2.8: CONVENTIONS' ID table has an F row and Layout names `docs/flows/` (static).
  - R2.9: every git step implement-phase's script takes is named in § Dev flow; with a `dev-*.md` override in a fixture, the run follows it (static + fixture).
  - R2.10: README and § Dev flow carry the new-window warning (static).
  - R3.5: a grill run in an empty folder leaves exactly one `Merge mode:` decision; a re-run doesn't ask again (fixture).
  - R4.4: to-plan asks before writing PLAN; on "one", PLAN has one phase with every In-Scope R-id (fixture).
  - R7.6: after the finished-phase fixture, `git diff <default>..phase/NN-slug` includes JUMPPOINT (unit + fixture).
  - R7.7: each mode does exactly its steps; no decision means by hand; red CI stops with the failure and no fix (unit).
  - R7.8: with an unmerged blocker the question is asked; on "stack", the phase branch starts from the blocker's branch (unit).
  - R7.9: two parallel phases each branch from main (unit).
  - R9.4: the relay asks with a stated proposal, and the written Next matches the answer (fixture).
  - R15.1: `/stretch` names every live S-id, changes no file and reads REQUIREMENTS only by section (fixture + static).
  - R15.2: a picked S-id ends retired with a new R-id written by amend (fixture).
  - R16.1: prototype names its origin, README NOTICE lists it, no "issue" wording is left (static).
  - R16.2: after a run, `git status` shows no prototype files and .gitignore lists each prototypes folder used (fixture).
  - R16.3: a finished run leaves one HISTORY entry; a settled choice greps to a D-id (fixture).
  - R16.4: the VISUAL-IDENTITY offer is in the UI branch and asked after a pick (static + fixture).
  - R17.1: output has no colour, font or image styling; with no Figma tools it writes HTML and doesn't fail (fixture).
  - R17.2: the docs/ diff after a run is one HISTORY entry (fixture).
  - R17.3: no SKILL.md requires a wireframe run (static).
  - R18.1: the template exists with fixed headings and a budget rule (static).
  - R18.2: no SKILL.md requires VISUAL-IDENTITY (static).
  - R18.3: to-phase-doc and the JUMPPOINT template mention VISUAL-IDENTITY conditionally (static).
  - R19.1–R19.4: on the two-set fixture, root `docs/` holds one standard set, no moved text uses an old ID, every link resolves, every renumbered ID greps to its map line, and the sources are gone (unit + fixture).
  - R19.5: each clashing term is asked once, and the merged GLOSSARY has one row per term (fixture).
  - R20.1: huh names its origin in SKILL and NOTICE, and uses GLOSSARY terms (static).
  - R20.2: CONVENTIONS has the free-text rule, and every SKILL.md that asks questions points to it (static).
  - R21.1–R21.3: `/to-flows` alone writes a file matching the FLOW template and its INDEX line; `grep F<n>.<m>` finds the step (fixture).
  - R21.2: an empty-folder grill run leaves INDEX.md saying `_None._` (fixture).
  - R21.4: a grill run that named flows leaves one file per flow, and the main context loads only the subagent's line (fixture).
  - R21.5: wireframe and prototype state the to-flows offer (static).
  - R21.6: to-phase-doc reads cited F-steps; the JUMPPOINT template links INDEX.md (static).
  - R22.1: on the attribution fixture, exactly the planted commits are flagged (unit).
  - R22.2: a push-mode run calls the script before `git push` (unit).
  - R22.3: after a run, no unpushed commit is flagged (unit).
  - N1.6: a written VISUAL-IDENTITY is at most 60 lines (fixture).
  - N6.3: with the HISTORY write forced to fail, both sources remain (unit).
  - N6.4: red or pending CI never merges (unit).
  - N6.5: pushed flagged commits are listed and unchanged (unit).
- **Acceptance for the phase:** on a throwaway test project, grill-requirements records a merge mode and writes `docs/flows/` through to-flows, to-plan asks one phase or several, implement-phase ends with JUMPPOINT committed on the phase branch, stretch, prototype, wireframe, merge-docs and huh each leave their documented output, and the attribution script strips a Claude trailer from an unpushed commit.
- **Prior art:** `tests/test_phase_git.py` (branch and worktree flows against fixture repos), `tests/test_skill_rules.py` (static SKILL.md rules), `tests/check-offer.py` (the offer protocol), `tests/test_restructure.py` and `tests/make-restructure-fixture.sh` (doc-set fixtures for merge-docs).

## Out of Scope

- Verifying and archiving phases 01, 02 and 04: their own `🔵` checks, separate from this phase.
- An idea queue skill: S8.
- Opinionated UI skills beyond prototype, wireframe and VISUAL-IDENTITY: S11.
- End-to-end screenshot tests for front ends: S9.
- Porting the personal ui-mvp-* skills: X8.
- A separate spike skill: X9.
- A git hook for attribution: D45.
- Fixing red CI automatically: D41.

## Further Notes

- R22's script is the only part that rewrites git history; keep it to unpushed commits only.
- Pocock's prototype and wait-what sources are in the installed mattpocock-skills plugin; copy them and attribute them, don't depend on them.
- The new rows under R2, R3, R4, R7 and R9 extend capabilities whose earlier rows sit in frozen phases 01, 02 and 04. Change those skills without breaking their existing checks.
