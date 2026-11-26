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
