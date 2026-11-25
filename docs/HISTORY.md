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
