# skills: Requirements

_Last updated: 2026-11-26_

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

### R3: grill-requirements (main starting point) `🔵`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R3.1 | Runs with no other skill or doc present | Works in an empty folder | `🔵` |
| R3.2 | Reads JUMPPOINT, REQUIREMENTS and code when they exist; update mode keeps IDs stable | Re-run changes only gaps and requested moves; existing IDs unchanged | `✅` |
| R3.3 | Writes REQUIREMENTS (incl. Decisions and Open Questions), GLOSSARY and HISTORY | All three exist after a first run; each D has its why in HISTORY | `🔵` |
| R3.4 | Keeps the current interview rules: four buckets, two-level IDs, acceptance criteria, rounds via AskUserQuestion with a recommended option | Output passes the template; every In-Scope/N child has a criterion | `✅` |

### R4: to-plan `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R4.1 | Groups R-ids into ordered phases with dependencies, defining phase boundaries, in PLAN.md | Every In-Scope R-id is in exactly one phase; no task text in PLAN | `✅` |
| R4.2 | Marks which phases can run in parallel | Each phase lists "blocked by" phases or "none" | `✅` |
| R4.3 | Re-run keeps numbers and contents of started or done phases | A re-run after a requirements change only adds or edits unstarted phases | `✅` |

### R5: to-phase-doc `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R5.1 | Writes `phases/NN-slug/phase.md` for one phase, synthesized from PLAN, its R rows, Decisions and GLOSSARY (adapted from Pocock's to-spec) | phase.md names its R-ids and D-ids and uses GLOSSARY terms | `✅` |
| R5.2 | Reads only the phase's R rows and the D-ids they touch, not all of REQUIREMENTS | Transcript shows grep/section reads only | `✅` |
| R5.3 | When a needed decision is missing, asks the user inline and records the answer as a new D-id (+ why in HISTORY) | No phase.md names a decision that isn't a D-id | `✅` |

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
| R9.2 | Each writing skill offers it as its last step; on yes it runs in a subagent | The user is asked; the main context doesn't load the update | `🔵` |
| R9.3 | Can be run by hand | `/update-jumppoint` works on its own | `✅` |

### R10: gather-jumppoint `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R10.1 | Reads JUMPPOINT, then only the files and IDs it links for the task; read-only | Passes the fresh-window test (N4.1) | `✅` |

### R11: amend `✅`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R11.1 | Edits a requirement or decision in place, IDs kept | Changed row keeps its ID | `✅` |
| R11.2 | Appends the old text and the why to HISTORY | HISTORY has one entry per amend | `✅` |
| R11.3 | Lists affected phases and tasks; updates unstarted ones, flags started ones stale for the user | Each affected item is updated or flagged; none silently left | `✅` |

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

## Stretch

- **S1: notes/ research docs**: written once, linked from tasks. _Why stretch:_ deferred by the user.
- **S2: Consistency evals**: run a skill twice on one input and diff the output shape. _Why stretch:_ manual checks first.
- **S3: Example project**: a filled-in sample `docs/` in the repo. _Why stretch:_ templates come first.
- **S4: Doc linter script**: budgets, ID uniqueness, dangling links. _Why stretch:_ nice guardrail, not needed to ship.
- **S5: Better tdd and review-phase**. _Why stretch:_ recreated as-is first; improved later.
- **S6: Small-project path** (e.g. skip to-phase-doc for one-phase projects). _Why stretch:_ main stack first.

_Queued ideas: not investigated yet, to be grilled later._

- **S7: Expanded amend**: broader change handling beyond single requirement/decision edits. _Why stretch:_ queued idea.
- **S8: Idea queue**: a skill that parks ideas as queued Stretch items without investigating them (what this request is doing by hand). _Why stretch:_ queued idea.
- **S9: End-to-end tests with screenshots** for front-end apps. _Why stretch:_ queued idea.
- **S10: build-mvp / prototype workflow**. _Why stretch:_ queued idea.
- **S11: Opinionated UI-dev skills**. _Why stretch:_ queued idea.

## Out-of-Scope

- **X1: Remote trackers** (GitHub Issues, Linear): local files only.
- **X2: Other agents** (Cursor, Codex): Claude Code only.
- **X3: Bundling grill-me**: stays external; README recommends it.
- **X4: Sessions table**: replaced by task-status claims (D10).
- **X5: CONTEXT.md**: was specific to the example repo; GLOSSARY.md only.
- **X6: Separate handoff skill**: replaced by update-jumppoint + gather-jumppoint.
- **X7: Separate DECISIONS.md**: decisions live in REQUIREMENTS.md (D4).

## Non-functional

### N1: Context efficiency `🔵`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| N1.1 | JUMPPOINT.md stays at or under 100 lines (budget may be raised later) | `wc -l` ≤ 100 after every update-jumppoint | `✅` |
| N1.2 | No skill reads HISTORY.md except by grep for a named ID, or on user request | No skill instruction opens HISTORY whole | `✅` |
| N1.3 | After creation, REQUIREMENTS.md is read by ID or section only (to-plan may read IDs and titles) | Skills grep or read sections, never the whole file | `✅` |
| N1.4 | update-jumppoint runs in a subagent | Main session loads only its result line | `🔵` |
| N1.5 | PLAN.md stays at or under 150 lines; done phases are one line each (D17) | `wc -l` ≤ 150 after every to-plan or update-status | `✅` |

### N2: Run consistency `🟡`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| N2.1 | Every doc is written from its pack template with fixed headings | Two runs produce the same headings in the same order | `✅` |
| N2.2 | Every skill step ends with a "done when" check | Each step in every SKILL.md has one | `✅` |
| N2.3 | Accuracy beats brevity: no size cap on SKILL.md; the user reviews drafts (D9) | User has reviewed each drafted skill | `⬜` |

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
| N6.2 | update-jumppoint asks before running | User sees the prompt every time | `🔵` |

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

## Open Questions

_None open._
