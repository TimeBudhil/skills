# skills: Requirements

_Last updated: 2026-12-24_

## Summary

**Problem:** Turn a developer's own decisions about requirements and architecture into code that matches them, reliably and with few tokens. Decisions are captured once in a standard doc set, and each later session (plan, phase, tasks, implement) reads only the slice it needs. Requirements and decisions keep changing, so the docs must absorb those changes and stay current and lean, without weakening implementation.

**Users:** The author, on Claude Code, scoping and building their own projects. Shareable with developer friends as a hygiene goal (no personal references).

**Success looks like:** One real project goes through the whole chain (grill-requirements → to-plan → to-phase-doc → to-tasks → parallel implement-phase windows) with no hand-written handoff. A fresh window resumes from `gather-jumppoint` alone. Two runs of grill-requirements on the same input give the same doc structure.

**Constraints:** None stated (no deadline). Claude Code only. Matt Pocock's to-spec / to-tickets / implement-spec are MIT-licensed and may be copied and adapted with attribution.

**Goals, in priority order on conflict:** run consistency first; then context efficiency, doc standardization, portability, traceability, resumability, parallel safety, scales down.

**Status tags:** `⬜` new · `🟡` partial · `🔵` built, not verified · `✅` verified.

## In-Scope

### R1: Plugin packaging `🔵`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R1.1 | The repo is a Claude Code plugin with a marketplace manifest | `/plugin marketplace add <repo>` then install lists every pack skill | `🔵` |
| R1.2 | README shows the main flow, one row per skill (purpose, reads, writes) and one row per doc | README has the flow diagram and a row for each skill and doc | `✅` |
| R1.3 | Vendored Pocock content carries MIT attribution | A NOTICE/LICENSE section names the source; each adapted skill names its origin | `✅` |
| R1.4 | The global `~/.claude/skills/grill-requirements` is removed once the plugin version works | Only the plugin's grill-requirements triggers | `🔵` |
| R1.5 | README recommends grill-me as an external, optional companion | README has a "Recommended with" line for grill-me | `✅` |

### R2: Standard doc set `🔵`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R2.1 | The pack ships one template file per doc (JUMPPOINT, REQUIREMENTS, PLAN, HISTORY, GLOSSARY, phase.md, task file) in one shared `templates/` folder; skills point to these files and never copy their content into SKILL.md (D19) | Editing one template changes the output of every skill that writes that doc; no SKILL.md contains a doc's headings | `🔵` |
| R2.2 | All docs live in the project's `docs/`, UPPERCASE names; phases in `docs/phases/NN-slug/phase.md`, tasks in `docs/phases/NN-slug/tasks/NN-slug.md` | A fresh project after the main flow has exactly this layout | `🔵` |
| R2.3 | ID scheme: R/N (with `.n` children), S, X, D, O; phase NN matches its PLAN number; task NN within its phase | IDs are never renumbered or reused; a removed ID stays retired | `✅` |
| R2.4 | Status tags `⬜ 🟡 🔵 ✅` on R/N rows, tasks and phases | Every row, task and phase carries exactly one tag | `✅` |
| R2.5 | REQUIREMENTS.md has a Decisions section (one-line D-ids) and Open Questions (O-ids); each D has a HISTORY entry with the why | Every D-id greps to one HISTORY entry | `🔵` |
| R2.6 | HISTORY.md is append-only, newest at bottom; entry = date, IDs, what changed, why, alternatives rejected | No skill edits or deletes an existing entry | `🔵` |
| R2.7 | Phase folders are committed; when a phase is done, a summary goes to HISTORY and the folder is deleted | After archive, the folder is gone and HISTORY has its summary naming the R-ids closed | `✅` |
| R2.8 | CONVENTIONS adds the F prefix (flow `F1`, step `F1.1`, unique across all flow files) and `docs/flows/` to the layout (D36, D37) | CONVENTIONS' ID table has an F row; a fresh project after a grill run has `docs/flows/INDEX.md` | `✅` |
| R2.9 | CONVENTIONS § Dev flow holds the pack's default dev flow as F-style steps: phase branch from main, task branches in worktrees, land, review, archive and JUMPPOINT on the phase branch, merge mode, then the user merges and opens a new window; a project's `docs/flows/dev-*.md` overrides it (D39, D40, D43) | Every git step implement-phase takes is a step in § Dev flow; with an override file present, skills follow the override | `✅` |
| R2.10 | README and § Dev flow warn that a new window sees the next step only after the phase PR (with its JUMPPOINT) is merged, unless gather-jumppoint is given the phase branch (R10.3, D40, D61) | Both carry the warning and name the branch form of the command | `✅` |

### R3: grill-requirements (main starting point) `🔵`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R3.1 | Runs with no other skill or doc present | Works in an empty folder | `🔵` |
| R3.2 | Reads JUMPPOINT, REQUIREMENTS and code when they exist; update mode keeps IDs stable | Re-run changes only gaps and requested moves; existing IDs unchanged | `✅` |
| R3.3 | Writes REQUIREMENTS (incl. Decisions and Open Questions), GLOSSARY and HISTORY | All three exist after a first run; each D has its why in HISTORY | `🔵` |
| R3.4 | Keeps the current interview rules: four buckets, two-level IDs, acceptance criteria, rounds via AskUserQuestion with a recommended option | Output passes the template; every In-Scope/N child has a criterion | `✅` |
| R3.5 | When the project has no merge-mode D-id, asks once how a finished phase reaches main (by hand, push + PR, or push + watch CI + merge; default by hand) and records it as a D-id (D24) | A first run on a new project leaves exactly one merge-mode D-id | `✅` |

### R4: to-plan `🔵`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R4.1 | Groups the R-ids with work still to do into ordered phases with dependencies, defining phase boundaries, in PLAN.md (D73) | Every In-Scope R-id with unbuilt work is in exactly one phase and a fully built capability needs none; no task text in PLAN | `🔵` |
| R4.2 | Marks which phases can run in parallel | Each phase lists "blocked by" phases or "none" | `✅` |
| R4.3 | Re-run keeps numbers and contents of started or done phases | A re-run after a requirements change only adds or edits unstarted phases | `✅` |
| R4.4 | Asks "one phase or several?" before grouping any R-ids (D31) | The question comes before PLAN is written; on "one", PLAN has a single phase holding every In-Scope R-id | `✅` |

### R5: to-phase-doc `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R5.1 | Writes `phases/NN-slug/phase.md` for one phase, synthesized from PLAN, its R rows, Decisions and GLOSSARY (adapted from Pocock's to-spec) | phase.md names its R-ids and D-ids and uses GLOSSARY terms | `✅` |
| R5.2 | Reads only the phase's R rows and the D-ids they touch, not all of REQUIREMENTS | Transcript shows grep/section reads only | `✅` |
| R5.3 | When a needed decision is missing, asks the user inline and records the answer as a new D-id (+ why in HISTORY) | No phase.md names a decision that isn't a D-id | `✅` |
| R5.4 | phase.md has a short Behaviours section in place of User Stories: one line per edge case the R rows don't already state, each with its R-id (D59) | A new phase.md has no user stories; each Behaviours line names an R-id; `grep -ri "user stor" skills templates README.md` finds nothing | `✅` |

### R6: to-tasks `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R6.1 | Breaks one phase into task files: what to build, blocked-by, R-ids, acceptance checklist, status (adapted from Pocock's to-tickets) | Every phase R-id is covered by at least one task | `✅` |
| R6.2 | Tasks are vertical slices sized for one context window; tasks with no shared blockers can run in parallel | Each task is demoable or verifiable on its own | `✅` |
| R6.3 | User approves the breakdown (granularity, blockers) before files are written | Files appear only after approval | `✅` |

### R7: implement-phase `🔵`
| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R7.1 | Takes a whole phase, or a subset of its tasks, as argument | `/implement-phase 03` and `/implement-phase 03 02,04` both work | `✅` |
| R7.2 | Works only frontier tasks (all blockers ✅, status ready) and claims each via update-status before starting | Two windows on the same phase never build the same task | `✅` |
| R7.3 | Carries its own branch/worktree flow and calls the pack's `tdd` per task and `review-phase` at the end via the Skill tool, as Pocock's implement-spec calls tdd and code-review; no outside skills | Runs with only this pack installed | `🔵` |
| R7.4 | Runs update-status as each task finishes | Task, R and phase tags are current at the end of the run | `✅` |
| R7.5 | When the phase is done, archives it (R2.7) | See R2.7 | `🔵` |
| R7.6 | Its last step always runs update-jumppoint and commits JUMPPOINT on the phase branch, in place of the offer (D30) | After a phase, `git diff <default>..phase/NN-slug` includes JUMPPOINT; merging it leaves no JUMPPOINT change behind | `✅` |
| R7.7 | Hands the finished phase to main by the project's merge-mode D-id: by hand (stop), push + PR, or push + watch CI + merge on green; no D-id means by hand (D24) | Each mode on a fixture repo does exactly its steps; a red CI run stops with the failure shown, and no fix is attempted (D41) | `✅` |
| R7.8 | When a phase it builds is blocked by a phase that is built but not merged to main, asks each time: wait, or branch from the unmerged phase branch (D42) | The question is asked; on "stack", `phase/NN-slug` starts from the blocker's branch | `✅` |
| R7.9 | Phases PLAN marks parallel each get their own branch from main and can merge in any order (D43) | Two parallel phases on a fixture each branch from main | `✅` |

### R8: update-status `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R8.1 | Sets task status: ready / in progress (+ branch, as the claim) / 🔵 / ✅ | A claimed task shows its branch name | `✅` |
| R8.2 | Sets R/N tags when every task covering a row reaches 🔵 or ✅ | Tag matches the lowest status among its tasks | `✅` |
| R8.3 | Sets phase status in PLAN; done when all its tasks are ✅ | Phase flips only when every task is ✅ | `✅` |
| R8.4 | Never edits JUMPPOINT | JUMPPOINT unchanged by update-status | `✅` |

### R9: update-jumppoint `🔵`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R9.1 | Creates or rewrites JUMPPOINT.md: read/update rules, doc index, next phase + links to its phase.md and R-ids, open questions blocking it | All four sections present; every link resolves | `✅` |
| R9.2 | Each writing skill except implement-phase (R7.6) offers it as its last step; on yes it runs in a subagent | The user is asked; the main context doesn't load the update | `🔵` |
| R9.3 | Can be run by hand | `/update-jumppoint` works on its own | `✅` |
| R9.4 | Proposes the next step from the project's state (e.g. no phase doc → to-phase-doc; phase done and next one not grilled → grill) and asks the user to confirm or change it; no fixed default (D23) | Each run asks with a stated proposal; the written Next matches the answer | `✅` |
| R9.5 | JUMPPOINT's Next lists suggested next steps: one main step the user wrote, plus 2–3 alternatives in other directions, each with its exact command (D60) | After a run, Next holds one main step and 2–3 alternatives, each with a command; the file is still ≤ 100 lines (N1.1) | `✅` |
| R9.6 | After it writes JUMPPOINT, prints the exact gather-jumppoint command to paste into a new window, naming the branch when that JUMPPOINT isn't on the default branch yet (D61) | On an unmerged phase branch the printed command names the branch; on the default branch it names none | `✅` |

### R10: gather-jumppoint `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R10.1 | Reads JUMPPOINT, then only the files and IDs it links for the task; read-only | Passes the fresh-window test (N4.1) | `✅` |
| R10.2 | Its brief shows every suggested next step in JUMPPOINT, main and alternatives, so the user picks (D60) | The brief lists each one with its command | `✅` |
| R10.3 | Takes an optional branch and reads JUMPPOINT and the docs it links from that branch, pushed or not, without checking it out (D61) | With JUMPPOINT only on an unpushed local branch, the command briefs from that branch and the current branch is unchanged | `✅` |

### R11: amend `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R11.1 | Edits a requirement or decision in place, IDs kept | Changed row keeps its ID | `✅` |
| R11.2 | Appends the old text and the why to HISTORY | HISTORY has one entry per amend | `✅` |
| R11.3 | Lists affected phases and tasks; updates unstarted ones, flags started ones stale for the user | Each affected item is updated or flagged; none silently left | `✅` |
| R11.4 | Adds a queued idea to Stretch on request, with no interview: the next free S-id, one line marked as a queued idea, and one HISTORY entry (D54) | One request adds exactly one S line and one HISTORY entry; no question about scope is asked | `✅` |
| R11.5 | Adds one new child row under an existing capability, with its acceptance criterion and a HISTORY entry; tweak uses it (D55) | The row takes the capability's next free child ID; no other row's text changes | `✅` |
| R11.6 | Adds a new capability with its first child row, with its acceptance criterion and a HISTORY entry; tweak uses it (D55) | The capability takes the next free R or N number, counting retired ones; a missing name, requirement, criterion or why writes nothing | `✅` |

### R12: restructure `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R12.1 | Maps a project's existing docs into the standard set; content that fits nowhere goes to HISTORY | Every source section is placed or archived; nothing dropped | `✅` |
| R12.2 | Asks whether to run grill-requirements in gap-fill or full mode, then runs it | The question is asked at the end of every run | `✅` |
| R12.3 | Piloted on a copy of japanese-dictionary-services | The copy ends in the R2.2 layout; the real repo is untouched | `✅` |
| R12.4 | Adds one line to the project's CLAUDE.md: read `docs/JUMPPOINT.md` first | CLAUDE.md has exactly one such line, added once | `✅` |

### R13: tdd `🔵`
| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R13.1 | Builds one task test-first (red, green, refactor), recreated from Pocock's tdd | Each task's commit includes tests that failed before the change | `🔵` |

### R14: review-phase `✅`
| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R14.1 | Reviews a phase's branch against its phase.md, tasks and R rows, plus code standards; recreated from Pocock's code-review | Report lists each finding with file and the R/task it breaks | `✅` |

### R15: _Retired 2026-12-24: the stretch skill is removed (D52)._ `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R15.1 | _Retired 2026-12-24: the stretch skill is removed (D52)._ | | `✅` |
| R15.2 | _Retired 2026-12-24: the stretch skill is removed (D52)._ | | `✅` |

### R16: prototype `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R16.1 | Copies Pocock's prototype (logic and UI branches) with MIT attribution, in the pack's terms; the logic branch is the proof-of-concept flow (D27, D28) | SKILL.md names its origin; README NOTICE lists it; no "issue" wording left | `✅` |
| R16.2 | Writes logic prototypes to `prototypes/<slug>/` at the project root, and UI prototypes to their own `prototypes/<slug>/` folder inside the app with a throwaway route; adds each folder to .gitignore if missing (D32) | After a run, `git status` shows no prototype files and .gitignore lists each prototypes folder used | `✅` |
| R16.3 | Records the verdict: a settled choice becomes a D-id plus a HISTORY line naming the prototype folder; a lesson with no choice is one HISTORY line (D33) | Every finished run leaves one HISTORY entry; a settled choice greps to a D-id | `✅` |
| R16.4 | The UI branch offers to write or update VISUAL-IDENTITY once the user picks a variant (D34) | The offer is asked; on yes the doc matches its template | `✅` |

### R17: wireframe `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R17.1 | Builds a low-fidelity prototype of the flows the user lists, spending fewer tokens than prototype: greyscale boxes, labels and links between screens, no styling; in Figma when a Figma MCP is connected, else as HTML in `prototypes/<slug>/` (D29, D32) | Output has no colour, font or image styling; with no Figma tools, a run produces HTML wireframes and doesn't fail | `✅` |
| R17.2 | Leaves in docs/ only one HISTORY line with the Figma link or folder path and the flows it settled, then offers grill-requirements | The docs/ diff after a run is one HISTORY entry | `✅` |
| R17.3 | Optional: no skill requires it before front-end work | The main flow runs on a front-end project with no wireframe run | `✅` |

### R18: VISUAL-IDENTITY doc `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R18.1 | The pack ships `templates/VISUAL-IDENTITY.md`: fixed headings for principles, tokens (colour, type, spacing), layout and how it was picked, with a line budget (D34) | Template exists with fixed headings and a budget rule | `✅` |
| R18.2 | Optional: no skill requires it; only prototype's UI branch offers to write it (a greyscale wireframe picks no look) | A back-end-only project runs the main flow with no VISUAL-IDENTITY | `✅` |
| R18.3 | When it exists, to-phase-doc reads it for phases that touch UI, and JUMPPOINT's doc index lists it | A UI phase.md cites it; the JUMPPOINT index has its row | `✅` |

### R19: merge-docs `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R19.1 | Merges two doc sets (e.g. a monorepo's `backend/docs` and `frontend/docs`) into one set at the repo root `docs/` (D35) | After a run, root `docs/` holds one standard set and the source `docs/` folders are gone | `✅` |
| R19.2 | Runs restructure first on any source set not in the pack's layout | A source with non-standard docs is restructured before the merge | `✅` |
| R19.3 | One set keeps its IDs; the other's move to the next free numbers, and every reference in its docs, phases and tasks is rewritten (D25) | No moved text still uses an old ID; every link resolves | `✅` |
| R19.4 | Writes one HISTORY entry with the full old-to-new ID map | Every renumbered ID greps to its map line | `✅` |
| R19.5 | Asks the user about each GLOSSARY term the two sets define differently | Merged GLOSSARY has one row per term; each clash was asked once | `✅` |

### R20: huh (re-pitch) `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R20.1 | A `huh` skill re-pitches the last message in plain words with its context and GLOSSARY terms; adapted from Pocock's wait-what under MIT (D26) | `/huh` after any message gives a re-pitch using GLOSSARY terms; README NOTICE lists the source | `✅` |
| R20.2 | CONVENTIONS rule: when a free-text answer to a skill's question is `/huh`, `/wait-what` or `?`, the skill re-pitches that question (what prompted it, each option's consequence) and asks it again | Answering `?` to any pack skill's question re-asks it with more context, not a guess | `✅` |

### R21: to-flows and flow docs `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R21.1 | The pack ships a FLOW template; each flow is `docs/flows/<kind>-<slug>.md` (kind `user`, `dev` or another word) with an F-id and numbered F-steps, each step naming the R or D ids it relies on (D36, D37) | Every flow file matches the template; `grep F2.3 docs/` finds the step and its uses | `✅` |
| R21.2 | `docs/flows/INDEX.md` is always written: one line per flow (F-id, kind, file, purpose), or `_None._` | A project with no flows has INDEX.md saying `_None._` | `✅` |
| R21.3 | `to-flows` writes or updates one flow from the user's description, a wireframe or a prototype; the user can run it directly (D38) | `/to-flows` alone writes a valid flow file and its INDEX line | `✅` |
| R21.4 | grill-requirements asks a designated set of flow questions and runs to-flows in a subagent with a brief of the answers, as the offer protocol runs update-jumppoint | After a grill run that named flows, each has a file; the main context loads only the subagent's result line | `✅` |
| R21.5 | wireframe and prototype offer to-flows when the run settled a flow | The offer is asked after a run that settled a flow | `✅` |
| R21.6 | to-phase-doc reads the flow steps that cite the phase's R-ids; JUMPPOINT's doc index links INDEX.md | A phase.md whose R-ids appear in a flow cites its F-steps | `✅` |

### R22: Attribution check `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R22.1 | A script flags commits whose author or committer is Claude/Anthropic, or whose message has a `Co-Authored-By: Claude` trailer or a "Generated with Claude Code" line (D44) | On a fixture branch with one of each, it flags exactly those commits | `✅` |
| R22.2 | The script runs on demand, and implement-phase calls it on the phase branch before pushing in the push + PR and push + watch CI + merge modes; no git hook (D45) | A push-mode run on a fixture with a flagged commit calls the script before `git push` | `✅` |
| R22.3 | On a hit, it strips the attribution from unpushed commits (drops the trailer and line, resets author and committer to the user's git identity); pushed commits are only listed (D46) | After a run, the branch's unpushed commits have no flagged commit | `✅` |

### R23: tweak `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R23.1 | Makes one quick code change from the user's request (a fix, a changed behaviour or an addition), with no grill, plan, phase doc or tasks | `/tweak <change>` on a fixture changes the code and creates no phase or task file | `✅` |
| R23.2 | Handles code fixes, changed behaviour and additions, one needing a new capability included; only a clearly too-big request stops, to let the user go on as a tweak or use the full planning flow (D55) | An addition needing a new capability is built and recorded through amend, never sent to grill-requirements; a clearly too-big request changes no file before the user chooses | `✅` |
| R23.3 | Works on its own branch `tweak/<slug>`, started from the current branch's HEAD in a separate worktree, where the change is committed; adds or updates a test when behaviour changes, runs the project's tests, summarizes what changed with the diff, and leaves the user's checkout as it was until they accept (D56) | At the final say the current branch, its HEAD and its uncommitted changes are as before, the change is committed on `tweak/<slug>`, and the test result and diff are shown | `✅` |
| R23.4 | Updates docs only when a requirement is reworded or added, through amend and update-status on the tweak's branch once the user accepts, so code and docs merge together; otherwise leaves docs/ untouched (D57) | An accepted pure bug fix leaves no docs/ diff; an accepted behaviour change merges its code, its row and one HISTORY entry together; a rejected tweak leaves docs/ as it was | `✅` |
| R23.5 | Starts one Sonnet agent to write the change; the main window asks before coding only when needed, checks the branch's diff against the request and the requirement rows, shows the result under an Asked, Changed, Extra and Requirements block, and asks every time whether to accept, adjust, keep the branch for later or reject (D63, D70, D74) | On a fixture run the edits come from one agent started on Sonnet, the reply opens with the Asked, Changed, Extra and Requirements block and the final question is asked; nothing reaches the user's branch before accept | `✅` |

### R24: get-takeaways `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R24.1 | Lists the current conversation's potential features, decisions and action items as three plain lists in chat, one line per item, marking an idea or action Claude raised and the user hasn't taken up `(AI-generated suggestion)` (D53, D72) | After a prototype conversation the reply has the three lists, an unanswered Claude idea carries the mark and the user's own don't; an empty list says none | `✅` |
| R24.2 | Reads no docs and writes no files, so it works in a project without the pack's docs (D53) | The transcript shows no file read or written; it runs in an empty folder | `✅` |

### R25: Agent models `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R25.1 | CONVENTIONS holds one table of the pack's agents and their default model: writers (update-jumppoint, implementers, tweak's writer, review fixes, merge conflicts, to-flows) on Sonnet, review-phase's two reviewers on Opus (D58) | Every agent a pack skill starts has a row | `✅` |
| R25.2 | Every skill that starts an agent passes the model the table gives | On a fixture run, implementers start on Sonnet and reviewers on Opus | `✅` |
| R25.3 | A project overrides the defaults with one decision line in REQUIREMENTS (D58) | With an override line, agents start on the models it names; with none, on the table's | `✅` |

## Stretch

- **S1: notes/ research docs**: written once, linked from tasks. _Why stretch:_ deferred by the user.
- **S2: Consistency evals**: run a skill twice on one input and diff the output shape. _Why stretch:_ manual checks first.
- **S3: Example project**: a filled-in sample `docs/` in the repo. _Why stretch:_ templates come first.
- **S4: Doc linter script**: budgets, ID uniqueness, dangling links. _Why stretch:_ nice guardrail, not needed to ship.
- **S5: Better tdd and review-phase**. _Why stretch:_ recreated as-is first; improved later.
- **S6:** _Retired 2026-12-07: replaced by R4.4 (to-plan asks one phase or several)._

_Queued ideas: not investigated yet, to be grilled later._

- **S7: Expanded amend**: broader change handling beyond single requirement/decision edits. _Why stretch:_ queued idea.
- **S8:** _Retired 2026-12-24: replaced by R11.4 (amend adds queued ideas)._
- **S9: End-to-end tests with screenshots** for front-end apps. _Why stretch:_ queued idea.
- **S10:** _Retired 2026-12-07: replaced by R16 (prototype)._
- **S11: Opinionated UI-dev skills**. _Why stretch:_ queued idea.
- **S12:** _Retired 2026-12-24: replaced by R9.6 (update-jumppoint prints the gather-jumppoint command)._
- **S13:** _Retired 2026-12-24: replaced by X11 (project summary skill)._
- **S14:** _Retired 2026-12-24: replaced by R25 (agent models)._

## Out-of-Scope

- **X1: Remote trackers** (GitHub Issues, Linear): local files only.
- **X2: Other agents** (Cursor, Codex): Claude Code only.
- **X3: Bundling grill-me**: stays external; README recommends it.
- **X4: Sessions table**: replaced by task-status claims (D10).
- **X5: CONTEXT.md**: was specific to the example repo; GLOSSARY.md only.
- **X6: Separate handoff skill**: replaced by update-jumppoint + gather-jumppoint.
- **X7: Separate DECISIONS.md**: decisions live in REQUIREMENTS.md (D4).
- **X8: Personal ui-mvp-prototype, ui-mvp-app, frontend-design skills**: not ported; the pack writes new skills for current needs (D27).
- **X9: Separate spike / POC skill**: prototype's logic branch covers it (D28).
- **X10:** _Retired 2026-12-07: replaced by R21 (flows in docs/flows/, written by to-flows)._
- **X11: Project summary skill**: gather-jumppoint already shows where the project stands.
- **X12: Gallery across prototypes**: cycling through one prototype's variants is enough.
- **X13: prototype on Sonnet by default**: prototype stays as is; the user asks for a Sonnet agent when they want one.

## Non-functional

### N1: Context efficiency `🔵`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| N1.1 | JUMPPOINT.md stays at or under 100 lines (budget may be raised later) | `wc -l` ≤ 100 after every update-jumppoint | `✅` |
| N1.2 | No skill reads HISTORY.md except by grep for a named ID, or on user request | No skill instruction opens HISTORY whole | `✅` |
| N1.3 | After creation, REQUIREMENTS.md is read by ID or section only (to-plan may read IDs and titles) | Skills grep or read sections, never the whole file | `✅` |
| N1.4 | update-jumppoint runs in a subagent | Main session loads only its result line | `🔵` |
| N1.5 | PLAN.md stays at or under 150 lines; done phases are one line each (D17) | `wc -l` ≤ 150 after every to-plan or update-status | `✅` |
| N1.6 | VISUAL-IDENTITY.md stays at or under 60 lines | `wc -l` ≤ 60 after every write | `✅` |

### N2: Run consistency `🟡`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| N2.1 | Every doc is written from its pack template with fixed headings | Two runs produce the same headings in the same order | `✅` |
| N2.2 | Every skill step ends with a "done when" check | Each step in every SKILL.md has one | `✅` |
| N2.3 | Accuracy beats brevity: no size cap on SKILL.md; the user reviews drafts (D9) | User has reviewed each drafted skill | `🟡` only the tweak and get-takeaways reviews are on record |

### N3: Portability `🔵`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| N3.1 | No personal names, paths or emails in the pack; the only exceptions are the plugin name `budhilthijm-skills` (D1) and the GitHub owner `TimeBudhil` in the repo address | `grep` for the author's name, home path and emails finds nothing except the plugin name, `TimeBudhil/skills` and the marketplace owner | `✅` |
| N3.2 | No dependency on skills outside the pack | Every skill runs with only this plugin installed | `🔵` |

### N4: Resumability `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| N4.1 | Fresh-window test | In a new window, gather-jumppoint alone lets Claude name the next phase, its open tasks and their R-ids, having read only JUMPPOINT and the files it links | `✅` |

### N5: Traceability `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| N5.1 | IDs link down the chain: R → phase → task → HISTORY | `grep -r R1.2 docs/` finds its row, its phase, its tasks, and its status | `✅` |

### N6: Safety `🔵`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| N6.1 | Archive writes the HISTORY summary before deleting the phase folder | A failed archive never leaves the folder deleted without a summary | `🔵` |
| N6.2 | update-jumppoint asks before running, except as implement-phase's last step (R7.6) | User sees the prompt every time outside implement-phase | `🔵` |
| N6.3 | merge-docs deletes the source doc sets only after its ID-map HISTORY entry is written and confirmed by grep | A failed HISTORY write leaves both sources in place | `✅` |
| N6.4 | The push + watch CI + merge mode never merges with CI failing or pending | A red or pending check stops the run with no merge | `✅` |
| N6.5 | The attribution check never rewrites a commit already on the remote | Pushed flagged commits are listed and unchanged | `✅` |

_Skipped areas:_ Accessibility, Reliability/availability, Scalability, Security (no services or secrets), Cost (token cost is N1), Compatibility beyond Claude Code (X2).

## Decisions

- **D1:** Package as a Claude Code plugin named `budhilthijm-skills`, in the GitHub repo `TimeBudhil/skills`.
- **D2:** Vendor and adapt Pocock's to-spec / to-tickets / implement-spec under MIT, renamed to-phase-doc / to-tasks / implement-phase.
- **D3:** Local files only, in `docs/`, UPPERCASE names.
- **D4:** Decisions live in REQUIREMENTS.md as one-line D-ids; the why goes to HISTORY.md.
- **D5:** Concrete tasks exist only as task files inside phase folders; requirements stay broad needs + testable behaviours.
- **D6:** PLAN.md uses phases (overrides the example repo's "no phases" rule).
- **D7:** JUMPPOINT.md is the read-first file and holds the read/update rules.
- **D8:** Run consistency wins when goals conflict.
- **D9:** No size cap on SKILL.md files; accuracy first, and the user reviews drafts.
- **D10:** Parallelism comes from task dependencies; a task's "in progress + branch" status is its claim.
- **D11:** The pack recreates tdd and review-phase as its own skills; implement-phase calls them, so there are no outside skill dependencies.
- **D14:** to-phase-doc asks inline for a missing decision and records it as a D-id.
- **D15:** restructure adds a one-line JUMPPOINT pointer to the project's CLAUDE.md.
- **D16:** Build the main stack first; small-project adjustments are Stretch (S6).
- **D17:** PLAN.md stays at or under 150 lines; done phases collapse to one line each.
- **D18:** The phase review skill is named `review-phase`, to avoid clashing with the built-in `/code-review`.
- **D19:** Doc templates are standalone files in one shared `templates/` folder, referenced by every skill, so a format change is made once.
- **D20:** One test seam for the whole pack: run a skill on a throwaway fixture project and check only the docs it leaves (headings, IDs, links, budgets).
- **D12:** GLOSSARY.md replaces the example repo's CONTEXT.md.
- **D13:** grill-me stays external and is recommended in the README.
- **D21:** A retired R or N row keeps its last tag, frozen; status roll-up skips it.
- **D22:** _Retired 2026-12-24: replaced by D52._
- **D23:** update-jumppoint proposes the next step from the project's state and asks the user; no fixed default.
- **D24:** How a finished phase reaches main is a per-project D-id (by hand, push + PR, push + watch CI + merge); default by hand, asked by grill-requirements, changed with amend.
- **D25:** merge-docs keeps one set's IDs, renumbers the other's to the next free IDs, and writes the map to HISTORY.
- **D26:** The pack ships its own re-pitch skill `huh` plus a CONVENTIONS rule for `?`-style free-text answers.
- **D27:** The pack's prototype skill is Pocock's prototype copied under MIT in the pack's terms; the personal ui-mvp-* skills stay out.
- **D28:** A proof of concept uses prototype's logic branch; no separate spike skill.
- **D29:** The wireframe skill uses Figma first with HTML as the fallback, and is optional for front-end work.
- **D30:** implement-phase always ends by running update-jumppoint on the phase branch, in place of the offer protocol.
- **D31:** to-plan asks "one phase or several?" before grouping.
- **D32:** Throwaway code is gitignored in a `prototypes/` folder: at the project root for logic prototypes and wireframes, and inside the app (own folder, throwaway route) for UI prototypes.
- **D33:** A prototype's verdict is a D-id (if it settled a choice) plus a HISTORY line naming its folder.
- **D34:** VISUAL-IDENTITY is an optional, low-token pack template offered by front-end skills.
- **D35:** merge-docs puts the merged set at the repo root `docs/` and deletes the source sets.
- **D36:** Flows live one per file in `docs/flows/<kind>-<slug>.md`, with an always-written `docs/flows/INDEX.md`.
- **D37:** Flows and their steps use a new F prefix (`F1`, `F1.1`), unique across all flow files.
- **D38:** A separate `to-flows` skill writes flows; grill-requirements runs it in a subagent with a brief, and wireframe and prototype offer it.
- **D39:** The pack's default dev flow is CONVENTIONS § Dev flow; a project's `docs/flows/dev-*.md` overrides it.
- **D40:** The dev flow ends: implement-phase → JUMPPOINT on the phase branch → PR + merge → new window; the user does the last two.
- **D41:** Red CI is the user's to handle; implement-phase doesn't attempt CI fixes.
- **D42:** When a blocking phase is built but unmerged, implement-phase asks each time whether to wait or stack on its branch.
- **D43:** Parallel phases each branch from main and merge in any order.
- **D44:** A Claude-attributed commit is one with a Claude/Anthropic author or committer, a Claude Co-Authored-By trailer, or a "Generated with Claude Code" line.
- **D45:** The attribution check is a script, run by hand or called by implement-phase before it pushes; no git hook.
- **D46:** On a hit, the check strips attribution from unpushed commits; pushed commits are only listed.
- **D47:** Phase 06 tests at three seams: script unit tests, static rule checks on SKILL.md and templates, and D20 fixture runs only where those can't reach.
- **D48:** update-jumppoint's next-step question is a two-step relay: the subagent proposes, the main window asks the user to write the next step (proposal as suggestion), the subagent writes it.
- **D49:** The merge-mode decision line reads `Merge mode: ` then exactly `by hand`, `push + PR` or `push + watch CI + merge`; the last match wins.
- **D50:** merge-docs asks which set keeps its IDs, suggesting the larger; the other set's phase numbers move in the same map.
- **D51:** merge-docs renumbers in-flight phases too (branches included), after asking about live phases and JUMPPOINT state; the user has the final say.
- **D52:** The stretch skill is removed; amend moves items between buckets, and the user reads Stretch in REQUIREMENTS.
- **D53:** `get-takeaways` lists a conversation's potential features, decisions and action items in chat only, as plain lists, Claude's ideas the user hasn't taken up included and marked as AI-generated suggestions.
- **D54:** amend adds queued ideas to Stretch; there is no separate queue skill.
- **D55:** `tweak` handles fixes, changed behaviour and additions, new capabilities included, and the docs catch up afterwards through amend; a clearly too-big request is the user's call: tweak anyway, or the full planning flow.
- **D56:** tweak works on its own branch `tweak/<slug>` in a worktree, runs the tests and commits there; the user has the final say (accept, adjust, keep for later, reject). Accepting is for the commit shown: the tweak's branch is first brought up to date with the user's branch inside the worktree, the docs are written there, and the user's branch is only fast-forwarded to it, refusing rather than touch uncommitted work; then the tweak's branch and worktree are removed. reject removes both and prints the commit. tweak never pushes.
- **D57:** tweak touches docs only when a requirement changes, through amend, on the tweak's branch after the user accepts.
- **D58:** Agent models are a fixed default in CONVENTIONS (writers Sonnet, reviewers Opus), overridable per project by one decision line.
- **D59:** Phase docs replace User Stories with a short Behaviours list of edge cases.
- **D60:** JUMPPOINT holds suggested next steps: one main step plus 2–3 alternatives.
- **D61:** gather-jumppoint can read from a named branch, and update-jumppoint prints the command for it.
- **D62:** Merge mode: by hand
- **D63:** tweak hands the writing to one Sonnet agent.
- **D64:** tweak sets the tag of a row it changed, on its branch before merging: `✅` if the acceptance check ran and passed, else `🔵`; PLAN isn't edited: the row counts under the phase that already holds its capability, and a capability tweak builds needs none (D73).
- **D65:** Phase 07 tests at phase 06's three seams (D47); headless runs only for tweak, get-takeaways, resuming from a branch, and one implement-phase run for the agent models.
- **D66:** The agent-models override line reads `Agent models: writers <model>, reviewers <model>`; the last match wins.
- **D67:** update-jumppoint proposes 3–4 next steps in one question; the user's pick or own text is the main step, the rest are the alternatives.
- **D68:** tweak starts from the last commit, so uncommitted work isn't in its branch: it asks before coding only when a file the change needs has uncommitted changes (go ahead from the last commit, or stop and commit first), says so when it matters, and accept refuses to merge over them.
- **D69:** When tests still fail or can't run after tweak's agent tried, tweak says so in its result and final question and doesn't recommend accepting; nothing reaches the user's branch unless they accept.
- **D70:** tweak has no standing go-ahead question before coding: it asks then only when a request can be read more than one way, a needed file has uncommitted changes (D68), the request is clearly too big (warn and let the user choose) or it may conflict with a requirement (D71); a too-big finding midway is asked too, with reject as a further option. After coding it always asks for the final say (D56).
- **D71:** tweak asks whenever a potential conflict with a requirement is found, before the code or at the final say, where accepting means rewording the row as shown; the rows it adds write no stale flags.
- **D72:** Anything Claude came up with for the user is called an AI-generated suggestion; what the user wrote or adopted isn't marked. CONVENTIONS states the rule once.
- **D73:** A capability whose live rows are all built needs no PLAN phase, because PLAN orders work still to do; an unstarted row in no phase is still reported.
- **D74:** tweak checks its branch's diff before showing it, against the request (anything missing goes back to the agent, anything extra is named) and against the requirement rows, and opens the result with the Asked, Changed, Extra and Requirements block; this replaces an announcement before the agent starts.

## Open Questions

_None open._
