# budhil-thijm-skills: History

Append-only, newest at bottom. Not read by default; grep by ID.

## 2026-11-25: Initial requirements (D1–D13)

From a grill-requirements session. The example repo `japanese-dictionary-services` was read as evidence of current practice, not as the target.

- **D1 plugin:** chosen over a plain skills folder so it installs with `/plugin marketplace add`. Rejected: plain folder, both.
- **D2 vendor Pocock:** keeps the pack self-contained and lets the skills write the standard docs. Rejected: depend on the plugin (less control over format), write from scratch.
- **D3 local docs/:** consistent with REQUIREMENTS and readable by any session. Rejected: GitHub Issues, configurable tracker, hidden dir, repo root, lowercase names.
- **D4 decisions in REQUIREMENTS:** the user treats requirements as the decisions; the why is rarely needed and can be looked up in HISTORY. Rejected: DECISIONS.md, decisions as R/N rows, a table in PLAN.md.
- **D5 tasks in phase folders:** requirements stay broad; nothing is copied between levels. Rejected: checklists in PLAN, requirement rows as tasks (the example repo's D95).
- **D6 phases:** the user wants an executable timeline split into phases. Overrides the example repo's "no phases, name work by R-ids".
- **D7 JUMPPOINT holds the rules:** it is the one file every session reads, so the read/update rules belong there. Rejected: rules in CLAUDE.md (example repo), rules only in skills. Name chosen by the user over START/STATUS/INDEX.
- **D8 consistency first:** the user's top goal.
- **D9 no SKILL.md cap:** accuracy and effectiveness matter more than size; the user will review drafts. Rejected: 150- and 300-line caps.
- **D10 claims via task status:** the dependency graph already says what can run in parallel. Rejected: a sessions table, unchecked manual assignment.
- **D11 built-in implement steps:** keeps N3.2. Improving them is S5.
- **D12 GLOSSARY only:** CONTEXT.md was specific to the example repo.
- **D13 grill-me external:** recommended in the README, not shipped.
- Handoff replaced by update-jumppoint (runs in a subagent, after asking) and gather-jumppoint, for separation of concerns.
- implement-phase takes a whole phase or a subset of tasks, because project sizes vary.
- restructure asks which grill-requirements mode to run, rather than picking one.

## 2026-11-25: Open questions O1–O4 answered (D14–D16, D11 revised)

- **D14 (O1):** to-phase-doc asks inline for a missing decision. Rejected: stopping and pointing to grill-me/amend.
- **D15 (O2):** restructure adds a one-line JUMPPOINT pointer to CLAUDE.md.
- **D11 revised (O3):** tdd and review-phase are separate pack skills called by implement-phase via the Skill tool, matching how Pocock's implement-spec calls tdd and code-review (checked in its SKILL.md steps 4 and 7). Rejected: steps inside implement-phase.
- **D16 (O4):** main stack first; small-project path is S6.

## 2026-11-25: O5, O6 accepted; ideas queued (D17, D18, S7–S11)

- **D17 (O5):** PLAN.md budget of 150 lines, done phases collapsed. Accepted as advised.
- **D18 (O6):** `review-phase` name accepted, to avoid the built-in `/code-review`.
- **S7–S11** added as queued ideas, deliberately not investigated: expanded amend, idea queue, screenshot e2e tests, build-mvp/prototype workflow, opinionated UI-dev skills. Queuing them this way is itself the S8 idea.

## 2026-11-25: R2.1 amended (D19)

- **Old R2.1:** "The pack ships one template per doc: JUMPPOINT, REQUIREMENTS, PLAN, HISTORY, GLOSSARY, phase.md, task file | Each template exists with fixed headings; every skill writes from its template".
- **Why:** the old text didn't say where templates live, so they could end up embedded in each skill's instructions (as the current grill-requirements' template.md sits in its own skill folder). One shared folder means a format is adjusted once and every skill follows it.
- **Affected:** phase 01 (not started), which already closes R2. No other phase or task changes.

## 2026-11-25: Phase docs 01–05 written (D20)

- All five phase docs were written by hand with Matt Pocock's to-spec structure, into `docs/phases/NN-slug/phase.md`, not an issue tracker (D3). The user asked for every phase at once, rather than just 01.
- **D20:** one test seam, run a skill on a fixture and check the docs it leaves. Rejected: headless `claude -p` scripts (could come later with S2), manual review only.
- **Fact checked:** plugin skills reach shared files through `${CLAUDE_PLUGIN_ROOT}`, which several official plugins use. That makes D19's shared `templates/` folder workable. `${CLAUDE_SKILL_DIR}` is for one skill's own files.

## 2026-11-25: Tasks for phases 01–05 written by hand

- 29 tasks in all (7, 7, 4, 6, 5), each a vertical slice with blockers, the R/N-ids it covers, an acceptance checklist and status ready. Every R child of each phase is covered by at least one task.
- The user asked for 04 and 05 too, rather than leaving them for to-tasks to generate (PLAN's earlier plan). The hand-written 04 tasks become the comparison fixture for to-tasks.
- Phase 01 tasks 02–04 are chained because all three edit grill-requirements; task 05 (templates) can run in parallel with 03–04.

## 2026-11-26: Phase 05 Change and migration archived (R11, R12)

- **R-ids closed:** R11, R12
- **Decisions:** D4, D15, D19
- **Notable choices:** Pilot added one to-tasks run so the fresh-window test had tasks to name; restructure leaves tasks to to-tasks; Restructure's safety check uses git status --ignored and the mapping marks removed files git can't recover, after the pilot lost gitignored specs on the copy; The run-consistency check is N2.1, not N2.3 as first cited; Restructure keeps a project's existing O-ids and starts new X-ids after the highest one in use; propagate.py keeps a looser Status pattern than update-status so annotated claimed lines still count as claimed; Pack skills cite no pack IDs in text meant for target projects (applied to restructure; amend still cites N1.2)
- **Branch:** phase/05-change-and-migration

## 2026-11-26: Build order and status recompute in the final review (N1.2, N4.1, N5.1)

- **Phase 05 built while phase 04 was `🔵`:** the orchestrator treated `🔵` as unblocking, because 04's remaining checks (plugin-only runs) couldn't run inside implementer subagents. PLAN's rule is that a phase starts when its blockers are `✅`; this was a deliberate exception for the build, not a rule change.
- **Overclaims downgraded:** 01/07 and 04/06 ticked "only this plugin enabled" checks that 01/01 and 04/01 left open. Both are now `🔵`, with their plugin-only checks unticked. Headless runs were skipped to save tokens, at the user's request, so 01/01, 01/07, 04/01 and 04/06 stay `🔵` and phase 04 stays unarchived.
- **Status recompute:** every task's status was re-applied through update_status.py, so REQUIREMENTS and PLAN match the task files. Phase 05's N rows (N1.2, N4.1, N5.1) were set from its archived tasks, which were all `✅`.
- **N tables reconciled with the template:** this repo's Non-functional tables got the template's Status column and heading tags, so update-status rolls them up.

## 2026-11-26: Retired rows keep a frozen tag (D21)

- **D21:** a retired R or N row keeps the tag it had when retired, frozen; roll-up neither sets it nor counts it in its capability. Retired rows otherwise pulled a finished capability down to `🟡`. Rejected: blanking the Status cell (the template gives every row one tag), and rolling retired rows up like live ones.

## 2026-11-26: Phase 03 Phase and task docs archived (R5, R6)

- **R-ids closed:** R5, R6
- **Decisions:** D2, D5, D10, D14
- **Notable choices:** to-phase-doc and to-tasks were checked against the hand-written phase 04 doc and tasks, which served as the comparison fixture; archived by hand after the final review, following CONVENTIONS § Archiving a phase (phase_git.py archive works only on a `phase/NN-slug` integration branch)
- **Branch:** build/all-phases (task branches p03-t01-02, p03-t03, p03-t04)

## 2026-11-26: Plugin renamed to `skills` (D1, N3.1)

- **D1:** the plugin and marketplace are now named `skills`, in the GitHub repo `TimeBudhil/skills`; skills are invoked as `/skills:<name>`. The user chose the rename to settle the conflict between the old name and N3.1. Rejected: keeping the old name and amending N3.1 to allow it.
- **D1 old text:** "Package as a Claude Code plugin in the `budhil-thijm-skills` repo."
- **N3.1:** now allows one exception, the GitHub owner `TimeBudhil` in the repo address and marketplace owner, since a GitHub install address can't avoid it. `tests/check-readme-notice.sh` reports those hits and fails on any other.
- **N3.1 old text:** "No personal names, paths or emails in the pack | `grep` for the author's name and home path finds nothing"

## 2026-11-26: Plugin renamed to `budhilthijm-skills` (D1, N3.1)

- **D1:** the plugin is now named `budhilthijm-skills` (skills invoked as `/budhilthijm-skills:<name>`); the marketplace stays `skills` and the repo `TimeBudhil/skills`. The user asked for this name. Rejected: keeping `skills`.
- **D1 old text:** "Package as a Claude Code plugin named `skills`, in the GitHub repo `TimeBudhil/skills`."
- **N3.1:** the plugin name is a second allowed exception next to the GitHub owner; `tests/check-readme-notice.sh` reports both and fails on anything else.
- **N3.1 old text:** "No personal names, paths or emails in the pack; the only exception is the GitHub owner `TimeBudhil` in the repo address"

## 2026-12-07: grill-requirements: new skills and refinements (R2.8–R2.10, R3.5, R4.4, R7.6–R7.9, R9.2, R9.4, R15–R22, N1.6, N6.2–N6.5, S6, S10, X8–X10, D22–D46, O7)

- **D22:** Stretch items are shown by a new read-only `stretch` skill that hands picked items to amend. The user wanted to see Stretch goals easily. Rejected: a Stretch section in gather-jumppoint (longer briefs, against N1); an HTML page.
- **D23:** update-jumppoint proposes the next step from the project's state and asks the user; no fixed default. The next step depends on where the project is (no phase doc → to-phase-doc; phase done and next not grilled → grill). Rejected: a fixed default next step.
- **D24:** Merge mode is a per-project D-id (by hand, push + PR, push + watch CI + merge), default by hand, asked by grill-requirements, changed with amend. User choice per project; a D-id keeps its history. Rejected: always by hand; always auto; a config file.
- **D25:** merge-docs keeps one set's IDs and renumbers the other's, with the map in HISTORY. Keeps the ID scheme unchanged. Rejected: area prefixes (BE-R1); linking separate doc sets.
- **D26:** The pack ships its own re-pitch skill `huh` plus a CONVENTIONS rule for `/huh`, `/wait-what` or `?` free-text answers. Slash commands don't run inside the question dialog's free-text box, and N3.2 forbids outside skills; the user wants their own skill, not Pocock's wait-what. Rejected: rule only; depending on Pocock's wait-what.
- **D27:** prototype is Pocock's prototype copied under MIT in the pack's terms; personal ui-mvp-prototype, ui-mvp-app, frontend-design stay out. The user found Pocock's skill the most useful and wants new skills for current needs. Rejected: rounds-to-VISUAL-IDENTITY rewrite; porting the ui-mvp-* skills.
- **D28:** A proof of concept uses prototype's logic branch. Good enough for POCs. Rejected: a separate spike skill.
- **D29:** wireframe uses Figma first, HTML as fallback, and is optional for front-end work. Wireframes are low-token flow identification; front-end work can use prototype + grill instead. Rejected: Figma required; a FLOWS doc as wireframe output.
- **D30:** implement-phase always ends by running update-jumppoint on the phase branch, in place of the offer. JUMPPOINT was updated after the phase branch, so it needed a second push, CI and merge, and new windows didn't see it. Rejected: keeping the offer, run on the branch.
- **D31:** to-plan asks "one phase or several?" before grouping. Phase boundaries split MVP work across phases. Rejected: to-plan asking for an MVP set; grill marking an MVP set.
- **D32:** prototype and wireframe write throwaway code to a gitignored `prototypes/` at the project root. Both are throwaway at different fidelity; matches the existing budhil-thijm/prototypes habit. Rejected: hidden `.prototypes/`; next to the code (Pocock's rule).
- **D33:** A prototype's verdict is a D-id (if it settled a choice) plus a HISTORY line naming its folder. The pack has no issues to record on. Rejected: recording it in the phase or task doc.
- **D34:** VISUAL-IDENTITY is an optional, low-token template offered by front-end skills. bt-portfolio showed the value; it must stay lean like the other docs. Rejected: required doc; Stretch for later; no doc.
- **D35:** merge-docs writes the merged set to the repo root `docs/` and deletes the sources. One set per repo. Rejected: merging into one subproject; asking each run.
- **D36:** Flows live one per file in `docs/flows/<kind>-<slug>.md`, with an always-written INDEX.md. User flows, dev flows and other kinds must stay distinct; INDEX keeps the folder present when empty. Rejected: one FLOWS.md; subfolders per kind; listing flows in JUMPPOINT.
- **D37:** Flows use a new F prefix (`F1`, `F1.1`), unique across files. Keeps traceability (N5) through flows. Rejected: headings without IDs.
- **D38:** A separate `to-flows` skill writes flows; grill-requirements runs it in a subagent with a brief, as update-jumppoint is run; wireframe and prototype offer it. Users may define a flow before or after prototyping. Rejected: grill writing flow files itself; grill only.
- **D39:** The default dev flow is CONVENTIONS § Dev flow; a project's `docs/flows/dev-*.md` overrides it. The git and CI rules were scattered in implement-phase and not findable from the docs. Rejected: copying a dev-flow template into every project.
- **D40:** The dev flow ends implement-phase → JUMPPOINT on the phase branch → PR + merge → new window, the last two by the user. A new window only sees the next step once that merge lands; the user must know this. Rejected: planning docs going straight to main.
- **D41:** Red CI is the user's to handle; implement-phase attempts no CI fixes. The user sees red CI when merging and reports back. Rejected: one automatic fix pass; stopping with a log excerpt.
- **D42:** When a blocking phase is built but unmerged, implement-phase asks each time: wait or stack. Case by case. Rejected: always refuse; always stack.
- **D43:** Parallel phases each branch from main and merge in any order. Rejected: one phase branch open at a time.
- **D44:** A Claude-attributed commit has a Claude/Anthropic author or committer, a Claude Co-Authored-By trailer, or a "Generated with Claude Code" line. Attribution is meant to be off, yet a `Co-Authored-By: Claude` trailer reached bt-portfolio. Rejected: author/committer only.
- **D45:** The attribution check is a script run as a git pre-push hook. Rejected: a PreToolUse hook on commit plus a land check; hook only.
- **D46:** On a hit, the check strips attribution from unpushed commits and aborts the push; pushed commits are only listed. A pre-push hook can't change what is being pushed, so it cleans and aborts for a re-push. Rejected: block and list for a manual fix.
- **S6:** retired, replaced by R4.4.
- **S6 old text:** **S6: Small-project path** (e.g. skip to-phase-doc for one-phase projects). _Why stretch:_ main stack first.
- **S10:** retired, replaced by R16.
- **S10 old text:** **S10: build-mvp / prototype workflow**. _Why stretch:_ queued idea.
- **X10:** added this session (FLOWS.md excluded) and retired the same session, replaced by R21.
- **X10 old text:** **X10: FLOWS.md doc**: wireframes are throwaway; settled flows become R rows through grill-requirements (D29).
- **R9.2 old text:** Each writing skill offers it as its last step; on yes it runs in a subagent.
- **N6.2 old text:** update-jumppoint asks before running | User sees the prompt every time.
- **O7:** opened: how the pre-push hook gets installed in each project.

## 2026-12-07: Decisions for phase 06 (D32, D45, D46, D47–D51, R16.2, R22.2, R22.3, O7)

- **D32:** revised: UI prototypes go in their own gitignored prototypes folder inside the app, with a throwaway route; logic prototypes and wireframes stay at the root. The user wants UI variants inside the app but separated. Rejected: standalone pages in the root folder only.
- **D32 old text:** prototype and wireframe write throwaway code to a gitignored `prototypes/` folder at the project root.
- **D45:** revised: the attribution check is a script run by hand or called by implement-phase before it pushes; no git hook. The user prefers a script a skill calls over a hook. Rejected: pre-push hook installed by implement-phase, by grill, or by hand.
- **D45 old text:** The attribution check is a script run as a git pre-push hook.
- **D46:** revised: no push is aborted, since there is no hook; the script strips unpushed commits and lists pushed ones.
- **D46 old text:** On a hit, the check strips attribution from unpushed commits and aborts the push; pushed commits are only listed.
- **D47:** Three test seams for phase 06: script unit tests, static rule checks, D20 fixture runs only where needed. Cheap regression checks. Rejected: D20 fixture runs only (more headless tokens).
- **D48:** update-jumppoint's question is a two-step relay where the user writes the next step and the proposal is a suggestion. Keeps N1.4 and the user ideally states the next step. Rejected: the caller computes the next step; running update-jumppoint in the main window.
- **D49:** Merge-mode decision has fixed wording `Merge mode: <mode>`; last match wins. Greppable by a script. Rejected: a tag at the end of the line.
- **D50:** merge-docs asks which set keeps its IDs, suggesting the larger; phases renumber in the same map. Fewer rewritten references. Rejected: first argument keeps.
- **D51:** merge-docs renumbers in-flight phases and their branches after asking checks; user has final say. Only a user who knows the pack runs it. Rejected: refusing on in-flight phases.
- **R16.2 old text:** Writes all prototype code to `prototypes/<slug>/` at the project root and adds `prototypes/` to .gitignore if missing (D32) | After a run, `git status` shows no prototype files and .gitignore has `prototypes/`
- **R22.2 old text:** The script runs as a git pre-push hook (D45) | A push of a branch with a flagged commit runs the script
- **R22.3 old text:** On a hit, it strips the attribution from unpushed commits (drops the trailer and line, resets author and committer to the user's git identity), aborts the push, and says to push again; pushed commits are only listed (D46) | After the hook, the branch has no flagged commit and the next push succeeds
- **O7:** closed: no hook, so nothing to install; answered by D45 (revised).

## 2026-12-08: Amended R18.2 (R18.2)

- **R18.2:** now: Optional: no skill requires it; only prototype's UI branch offers to write it (a greyscale wireframe picks no look). a wireframe is greyscale and picks no look; user decision in phase 06 review.
- **R18.2 old text:** Optional: no skill requires it; front-end skills (prototype UI, wireframe) offer to write it

## 2026-12-08: Phase 06 Skill refinements and new skills archived (R2.8–R2.10, R3.5, R4.4, R7.6–R7.9, R9.4, R15, R16, R17, R18, R19, R20, R21, R22)

- **R-ids closed:** R2.8–R2.10, R3.5, R4.4, R7.6–R7.9, R9.4, R15, R16, R17, R18, R19, R20, R21, R22
- **Decisions:** D2, D11, D19, D20, D22–D51
- **Notable choices:** implement-phase auto mode merges with gh pr merge --merge (a merge commit, not squash or rebase); Attribution check before push: exit 2 (flagged commits already on the remote) lists them and the push continues; exit 1 stops with nothing pushed; to-plan: answering 'one' on a re-run puts every In-Scope R-id not already in a frozen phase into one new phase; The default dev flow lives in CONVENTIONS § Dev flow as steps 1-7 citing D-ids, with no F-id; a docs/flows/dev-*.md overrides it; merge-docs renumbers IDs inside the moved set's HISTORY under a CONVENTIONS exception citing D25; merged HISTORY is ordered by date with the ID map last; same-named moved flow files are kept as <name>-2.md; R18.2 amended in review: only prototype's UI branch offers VISUAL-IDENTITY; wireframe drops the JUMPPOINT offer to keep R17.2's one-HISTORY-entry rule; Not done (judgement): splitting phase_git.py, and sharing helpers between phase_git.py and merge_docs.py (the pack allows one documented cross-skill import)
- **Branch:** phase/06-skill-refinements-and-new-skills

## 2026-12-08: Ideas queued (S12–S14)

- **S12–S14** added as queued ideas, deliberately not investigated: next-window command after update-jumppoint, a summarize skill with investigative agents, a model split (Sonnet/Opus) decided on the first grill-requirements run.

## 2026-12-24: grill-requirements: tweak, get-takeaways, agent models and refinements (R2.10, R5.4, R9.5, R9.6, R10.2, R10.3, R11.4, R11.5, R15, R23–R25, S8, S12–S14, X11–X13, D22, D52–D62, O8)

- **D52:** The stretch skill is removed. amend already moves and adjusts requirements, so a second skill is redundant. Rejected: moving the Stretch listing into amend; making stretch move items both ways.
- **D53:** get-takeaways lists in chat only, as plain lists. After a prototype the hard part is catching the decisions and possible requirements; a plain list is cheapest and commits nothing. Rejected: sorting and saving items; a notes file; handing the list to grill-requirements; a next command or matching ID per item.
- **D54:** amend adds queued ideas. It is where documentation gets adjusted, and it saves a skill. Rejected: a separate queue skill; adding them by hand.
- **D55:** tweak stops at a new capability. The line is easy to check and covers most minor tweaks. Rejected: stopping at any requirement change; never stopping, only warning.
- **D56:** tweak uses the current branch, runs the tests and doesn't commit. Lightest option, and nothing is committed without the user. Rejected: committing itself; its own small branch.
- **D57:** tweak records only what changed. Keeps docs lean; git records pure fixes. Rejected: a HISTORY line for every tweak; a JUMPPOINT offer each time.
- **D58:** Fixed model defaults with a per-project override. The cheap model writes and the strong one judges, with no extra grill question. Rejected: no override; asking on the first grill (S14); leaving agents the user didn't name, or the reviewers, on the session's model.
- **D59:** Behaviours replaces User Stories. The user doesn't need the stories, but to-tasks needs the edge cases. Rejected: deleting the section; working out edge cases in to-tasks.
- **D60:** One main step plus 2–3 alternatives, all suggested next steps. The user should be able to go in another direction. Rejected: alternatives only when asked; one step as before.
- **D61:** gather-jumppoint takes a branch, and update-jumppoint prints the command. The user needs to resume when JUMPPOINT is on a branch that isn't pushed or pulled. Rejected: leaving S12 queued.
- **D62:** Merge mode: by hand. It is how the project already works; the user accepted the recommendation. Rejected: push + PR; push + watch CI + merge.
- **O8:** opened: status tag and PLAN coverage of rows changed by tweak.
- **X11:** project summary skill excluded; gather-jumppoint does a similar thing. **X12:** gallery across prototypes excluded; prototype works well today. **X13:** prototype on Sonnet by default excluded; the user will ask for it.
- **R2.10 old text:** | R2.10 | README and § Dev flow warn that a new window sees the next step only after the phase PR (with its JUMPPOINT) is merged (D40) | Both carry the warning | `✅` |
- **R15.1 old text:** | R15.1 | Lists every live S item with its one line and its "why stretch", reading only REQUIREMENTS' Stretch section; read-only (D22) | Output names every non-retired S-id; transcript shows a section read only; no file changed | `✅` |
- **R15.2 old text:** | R15.2 | The user picks items to promote; each is handed to amend (Stretch → In-Scope) | Each picked S-id ends retired with a new R-id, written by amend, not by stretch | `✅` |
- **S8 old text:** - **S8: Idea queue**: a skill that parks ideas as queued Stretch items without investigating them (what this request is doing by hand). _Why stretch:_ queued idea.
- **S12 old text:** - **S12: Next-window command from update-jumppoint**: after it runs, update-jumppoint prints the exact command to paste into a new Claude window. _Why stretch:_ queued idea.
- **S13 old text:** - **S13: Summarize skill**: summarizes a whole project using investigative agents; needs grilling. _Why stretch:_ queued idea.
- **S14 old text:** - **S14: Model split on first grill**: the first grill-requirements run decides which agents run on Sonnet, which on Opus (or other models). _Why stretch:_ queued idea.
- **D22 old text:** - **D22:** Stretch items are shown by a new read-only `stretch` skill that hands picked items to amend.
- **R15 old text:** ### R15: stretch (Stretch viewer) `✅`

## 2026-12-24: tweak writes through a Sonnet agent (R23.5, R25.1, D63)

- **D63:** tweak starts one Sonnet agent to write the change. The user asked for it, in line with D58 (writers on Sonnet). Rejected: none named.
- **R25.1:** tweak's writer added to the list of Sonnet writers.
- **R25.1 old text:** CONVENTIONS holds one table of the pack's agents and their default model: writers (update-jumppoint, implementers, review fixes, merge conflicts, to-flows) on Sonnet, review-phase's two reviewers on Opus (D58)

## 2026-12-24: Decisions for phase 07 (D64–D69, O8)

- **D64:** tweak sets the tag itself and PLAN doesn't change (answers O8). tweak has no task for update-status to roll up from, and the capability is already in a phase. Rejected: none named; the user accepted the suggestion.
- **D65:** Same three seams as phase 06. Existing test files can be extended and headless tokens stay low. Rejected: no headless runs; headless runs for every changed skill.
- **D66:** The override names two roles. Easy to write and check, and it works like the merge-mode line. Rejected: one model per named agent.
- **D67:** The user picks the main step from the proposed list, and the others become the alternatives. Still one question, and no alternative is saved unseen. Refines D48's relay. Rejected: asking only about the main step.
- **D68:** Continue on a dirty tree, ask on overlap. Several tweaks in a row work without commits between them. Rejected: always asking; refusing until clean.
- **D69:** Ask the user when tests still fail. The user wants to decide each time. Rejected: always keeping the code and skipping the docs; undoing the change; keeping both with a partial tag.
- **O8 closed:** answered by D64. Old text: - **O8:** How does a row tweak adds or changes get its status tag, and which PLAN phase counts it, given that tags move only through update-status, from tasks? Blocks R23's phase doc; the user decides.

## 2026-12-24: Amended D65 (D65)

- **D65:** now: Phase 07 tests at phase 06's three seams (D47); headless runs only for tweak, get-takeaways, resuming from a branch, and one implement-phase run for the agent models. R25.2 is only met by seeing implementers start on Sonnet and reviewers on Opus; the user approved one extra run with the task breakdown. Rejected: leaving task 03 built but not verified, which would block task 06.
- **D65 old text:** Phase 07 tests at phase 06's three seams (D47); headless runs only for tweak, get-takeaways and resuming from a branch.

## 2026-12-24: Amended R4.1, R23.1, R23.2, R23.5, R24.1, D53, D55, D64 (R4.1, R23.1, R23.2, R23.5, R24.1, D53, D55, D64)

- **R4.1:** now: Groups the R-ids with work still to do into ordered phases with dependencies, defining phase boundaries, in PLAN.md (D73) | criterion: Every In-Scope R-id with unbuilt work is in exactly one phase and a fully built capability needs none; no task text in PLAN. The user, reviewing the tweak and get-takeaways drafts: "suggestions are also helpful, but note them as 'ai-generated'"; "tweak is not meant to go to grill requirements, it will be done retrospectively. the point of tweak is to make fixes faster and the documentation can catch up afterwards, instead of grill requirements it'd be amend, which can then add new requirements"; "if a potential conflict is picked up, the user is asked"; tweak "is not just fixes, but also additions"; go-ahead before coding only when unclear, and a clearly too-big request warns and lets the user choose. Rejected: sending new capabilities to grill-requirements; a standing go-ahead question before coding. The quoted words are about tweak; that a built capability needs no phase was the orchestrator's choice, told to the user (D73).
- **R4.1 old text:** Groups R-ids into ordered phases with dependencies, defining phase boundaries, in PLAN.md | criterion: Every In-Scope R-id is in exactly one phase; no task text in PLAN
- **R23.1:** now: Makes one quick code change from the user's request (a fix, a changed behaviour or an addition), with no grill, plan, phase doc or tasks. The user, reviewing the tweak and get-takeaways drafts: "suggestions are also helpful, but note them as 'ai-generated'"; "tweak is not meant to go to grill requirements, it will be done retrospectively. the point of tweak is to make fixes faster and the documentation can catch up afterwards, instead of grill requirements it'd be amend, which can then add new requirements"; "if a potential conflict is picked up, the user is asked"; tweak "is not just fixes, but also additions"; go-ahead before coding only when unclear, and a clearly too-big request warns and lets the user choose. Rejected: sending new capabilities to grill-requirements; a standing go-ahead question before coding.
- **R23.1 old text:** Makes one minor code change from the user's request, with no grill, plan, phase doc or tasks
- **R23.2:** now: Handles code fixes, changed behaviour and additions, one needing a new capability included; only a clearly too-big request stops, to let the user go on as a tweak or use the full planning flow (D55) | criterion: An addition needing a new capability is built and recorded through amend, never sent to grill-requirements; a clearly too-big request changes no file before the user chooses. The user, reviewing the tweak and get-takeaways drafts: "suggestions are also helpful, but note them as 'ai-generated'"; "tweak is not meant to go to grill requirements, it will be done retrospectively. the point of tweak is to make fixes faster and the documentation can catch up afterwards, instead of grill requirements it'd be amend, which can then add new requirements"; "if a potential conflict is picked up, the user is asked"; tweak "is not just fixes, but also additions"; go-ahead before coding only when unclear, and a clearly too-big request warns and lets the user choose. Rejected: sending new capabilities to grill-requirements; a standing go-ahead question before coding.
- **R23.2 old text:** Handles code fixes, a reworded requirement, or one small behaviour under an existing capability; anything needing a new capability stops and names the full flow (D55) | criterion: A request needing a new capability changes no file and points to grill-requirements
- **R23.5:** now: Starts one Sonnet agent to write the change; the main window says what will change, asks first only when unclear, and shows the result (D63, D70) | criterion: On a fixture run, a clear request starts with no go-ahead question and the edits come from one agent started on Sonnet. The user, reviewing the tweak and get-takeaways drafts: "suggestions are also helpful, but note them as 'ai-generated'"; "tweak is not meant to go to grill requirements, it will be done retrospectively. the point of tweak is to make fixes faster and the documentation can catch up afterwards, instead of grill requirements it'd be amend, which can then add new requirements"; "if a potential conflict is picked up, the user is asked"; tweak "is not just fixes, but also additions"; go-ahead before coding only when unclear, and a clearly too-big request warns and lets the user choose. Rejected: sending new capabilities to grill-requirements; a standing go-ahead question before coding.
- **R23.5 old text:** Starts one Sonnet agent to write the change; the main window agrees the change with the user and shows the result (D63) | criterion: On a fixture run, the edits come from one agent started on Sonnet
- **R24.1:** now: Lists the current conversation's potential features, decisions and action items as three plain lists in chat, one line per item, marking an idea or action Claude raised and the user hasn't taken up `(AI-generated suggestion)` (D53, D72) | criterion: After a prototype conversation the reply has the three lists, an unanswered Claude idea carries the mark and the user's own don't; an empty list says none. The user, reviewing the tweak and get-takeaways drafts: "suggestions are also helpful, but note them as 'ai-generated'"; "tweak is not meant to go to grill requirements, it will be done retrospectively. the point of tweak is to make fixes faster and the documentation can catch up afterwards, instead of grill requirements it'd be amend, which can then add new requirements"; "if a potential conflict is picked up, the user is asked"; tweak "is not just fixes, but also additions"; go-ahead before coding only when unclear, and a clearly too-big request warns and lets the user choose. Rejected: sending new capabilities to grill-requirements; a standing go-ahead question before coding.
- **R24.1 old text:** Lists the current conversation's potential features, decisions and action items as three plain lists in chat, one line per item (D53) | criterion: After a prototype conversation, the reply has the three lists; an empty one says none
- **D53:** now: `get-takeaways` lists a conversation's potential features, decisions and action items in chat only, as plain lists, Claude's ideas the user hasn't taken up included and marked as AI-generated suggestions. The user, reviewing the tweak and get-takeaways drafts: "suggestions are also helpful, but note them as 'ai-generated'"; "tweak is not meant to go to grill requirements, it will be done retrospectively. the point of tweak is to make fixes faster and the documentation can catch up afterwards, instead of grill requirements it'd be amend, which can then add new requirements"; "if a potential conflict is picked up, the user is asked"; tweak "is not just fixes, but also additions"; go-ahead before coding only when unclear, and a clearly too-big request warns and lets the user choose. Rejected: sending new capabilities to grill-requirements; a standing go-ahead question before coding.
- **D53 old text:** `get-takeaways` lists a conversation's potential features, decisions and action items in chat only, as plain lists.
- **D55:** now: `tweak` handles fixes, changed behaviour and additions, new capabilities included, and the docs catch up afterwards through amend; a clearly too-big request is the user's call: tweak anyway, or the full planning flow. The user, reviewing the tweak and get-takeaways drafts: "suggestions are also helpful, but note them as 'ai-generated'"; "tweak is not meant to go to grill requirements, it will be done retrospectively. the point of tweak is to make fixes faster and the documentation can catch up afterwards, instead of grill requirements it'd be amend, which can then add new requirements"; "if a potential conflict is picked up, the user is asked"; tweak "is not just fixes, but also additions"; go-ahead before coding only when unclear, and a clearly too-big request warns and lets the user choose. Rejected: sending new capabilities to grill-requirements; a standing go-ahead question before coding.
- **D55 old text:** `tweak` handles changes up to one small behaviour under an existing capability; a new capability goes through the full flow.
- **D64:** now: tweak sets the tag of a row it changed: `✅` if the acceptance check ran and passed, else `🔵`; PLAN isn't edited: the row counts under the phase that already holds its capability, and a capability tweak builds needs none (D73). The user, reviewing the tweak and get-takeaways drafts: "suggestions are also helpful, but note them as 'ai-generated'"; "tweak is not meant to go to grill requirements, it will be done retrospectively. the point of tweak is to make fixes faster and the documentation can catch up afterwards, instead of grill requirements it'd be amend, which can then add new requirements"; "if a potential conflict is picked up, the user is asked"; tweak "is not just fixes, but also additions"; go-ahead before coding only when unclear, and a clearly too-big request warns and lets the user choose. Rejected: sending new capabilities to grill-requirements; a standing go-ahead question before coding. The quoted words are about tweak; that a built capability needs no phase was the orchestrator's choice, told to the user (D73).
- **D64 old text:** tweak sets the tag of a row it changed: `✅` if the acceptance check ran and passed, else `🔵`; the row counts under the phase that already holds its capability.

## 2026-12-24: Added R11.6 (R11.6)

- **R11.6:** new: Adds a new capability with its first child row, with its acceptance criterion and a HISTORY entry; tweak uses it (D55) | criterion: The capability takes the next free R or N number, counting retired ones; a missing name, requirement, criterion or why writes nothing. The user, reviewing the tweak and get-takeaways drafts: "suggestions are also helpful, but note them as 'ai-generated'"; "tweak is not meant to go to grill requirements, it will be done retrospectively. the point of tweak is to make fixes faster and the documentation can catch up afterwards, instead of grill requirements it'd be amend, which can then add new requirements"; "if a potential conflict is picked up, the user is asked"; tweak "is not just fixes, but also additions"; go-ahead before coding only when unclear, and a clearly too-big request warns and lets the user choose.

## 2026-12-24: Decided how tweak asks, the AI-generated wording and built capabilities (D70, D71, D72, D73)

- **D70:** tweak asks before coding only when a request can be read more than one way, or when a file with uncommitted changes must be edited (D68); a request that is clearly too big warns and lets the user choose, before coding or midway, with undo midway. The user: "the point of tweak is to make fixes faster"; on the go-ahead, only when unclear; on a clearly too-big request, warn and let them choose. Rejected: a standing go-ahead question; stopping at a new capability.
- **D71:** tweak asks whenever a potential conflict with a requirement is found, before or after the code; the rows it adds write no stale flags. The user: "if a potential conflict is picked up, the user is asked". Rejected: asking only before the code; asking when there is no conflict.
- **D72:** Anything Claude came up with for the user is called an AI-generated suggestion; what the user wrote or adopted isn't marked. CONVENTIONS states the rule once. The user: "suggestions are also helpful, but note them as 'ai-generated' (also throughout the skillsets, utilize 'ai-generated suggestion' instead of 'suggestion')". Rejected: leaving Claude's unanswered ideas out of the takeaways.
- **D73:** A capability whose live rows are all built needs no PLAN phase, because PLAN orders work still to do; an unstarted row in no phase is still reported. The orchestrator's choice, told to the user, not the user's own words: PLAN orders work still to do, so a capability that is already built needs no phase. It follows from the user's decision that tweak's "documentation can catch up afterwards", through amend, which "can then add new requirements". Rejected: a phase for every built capability.

## 2026-12-24: Amended R23.5, D70 (R23.5, D70)

- **R23.5:** now: Starts one Sonnet agent to write the change; the main window asks before coding only when needed, checks the finished diff against the request and the requirement rows, and shows the result under an Asked, Changed, Extra and Conflicts block (D63, D70, D74) | criterion: On a fixture run the edits come from one agent started on Sonnet and the reply opens with the Asked, Changed, Extra and Conflicts block above the diff and test result; an extra change or a conflict is asked about before the work is shown as done or docs change. The user, on tweak skipping its statement before the agent: "how about a diff after that the skill does activate, and check itself?" The reading of it as a self-check of the finished diff is the orchestrator's, told to the user, who did not object. D70's "only" was untrue, since tweak also asks on a conflict or a clearly too-big request.
- **R23.5 old text:** Starts one Sonnet agent to write the change; the main window says what will change, asks first only when unclear, and shows the result (D63, D70) | criterion: On a fixture run, a clear request starts with no go-ahead question and the edits come from one agent started on Sonnet
- **D70:** now: tweak has no standing go-ahead question: before coding it asks only when a request can be read more than one way, a file with uncommitted changes must be edited (D68), the request is clearly too big (warn and let the user choose) or it may conflict with a requirement (D71); a too-big finding midway is asked too, with undo as a further option. The user, on tweak skipping its statement before the agent: "how about a diff after that the skill does activate, and check itself?" The reading of it as a self-check of the finished diff is the orchestrator's, told to the user, who did not object. D70's "only" was untrue, since tweak also asks on a conflict or a clearly too-big request.
- **D70 old text:** tweak asks before coding only when a request can be read more than one way, or when a file with uncommitted changes must be edited (D68); a request that is clearly too big warns and lets the user choose, before coding or midway, with undo midway.

## 2026-12-24: Decided that tweak checks its own diff (D74)

- **D74:** tweak checks its own finished diff before showing it, against the request (anything missing goes back to the agent, anything extra is asked about) and against the requirement rows, and opens the result with the Asked, Changed, Extra and Conflicts block; this replaces an announcement before the agent starts. The user, on the statement before the agent being skipped: "how about a diff after that the skill does activate, and check itself?" The reading of those words as the block and the checks above is the orchestrator's, told to the user, who did not object. Rejected: the required statement before the agent starts, which was skipped in headless runs.
