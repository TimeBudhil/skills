---
name: update-jumppoint
description: Rewrite docs/JUMPPOINT.md, the read-first file, from its template - read/update rules, doc index, the next phase with links to its phase doc and R-ids, and the open questions that block it. Use when the user runs /update-jumppoint, asks to refresh or regenerate JUMPPOINT, or a writing skill's last step runs it after a yes.
---

# Update Jumppoint

Rewrite `docs/JUMPPOINT.md` so a fresh session knows where things stand after reading only that file. This is the only skill that writes JUMPPOINT. It writes nothing else.

## The doc you write

- `${CLAUDE_PLUGIN_ROOT}/templates/JUMPPOINT.md`: the skeleton and its rules (headings, what each section holds, the 100-line budget).
- `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md`: layout, IDs, status tags.

Read both whole before step 1. If they and this file ever disagree on the doc's shape, they win.

## Process

### 1. Gather the state, cheaply

Read only these, and only the parts named:

- **PLAN:** `docs/PLAN.md`, the title line, the Phases table and the `**Parallel:**` line. Then only the `## NN:` section of the phase you pick in step 2. If there's no PLAN, the next action is `to-plan` (or `grill-requirements` if there's no `docs/REQUIREMENTS.md` either).
- **Open questions:** `docs/REQUIREMENTS.md`, only its `## Open Questions` section (`sed -n '/^## Open Questions/,/^## /p'`). Never the whole file.
- **Phase folders:** list `docs/phases/`.
- **Tasks of the picked phase:** grep `**Status:**` and `**Blocked by:**` in `docs/phases/<NN-slug>/tasks/*.md`. Don't read task files whole.

Don't read HISTORY, GLOSSARY, phase docs or code. The old JUMPPOINT isn't an input: the file is rebuilt, not edited.

Done when you have the Phases table rows, the open O-ids, the folder list, and the picked phase's task status and blocker lines.

### 2. Pick the next phase and action

- **Next phase:** the lowest-numbered phase in the Phases table whose status isn't `✅` and whose Blocked by phases are all `✅` (the template's rule). Use the table's tags as written.
- **Next action**, first that applies:
  - the phase has no folder under `docs/phases/`: run `to-phase-doc` on it;
  - the folder has no `tasks/`: run `to-tasks` on it;
  - there are frontier tasks (status `⬜` and every task in Blocked by is `✅`, or `None`): link each one, then name `implement-phase` on the phase;
  - every unfinished task is claimed (`🟡`) or `🔵`: say which, with branches, and that they need finishing or verifying;
  - every task is `✅`: the phase is ready to archive (see the archive rule in CONVENTIONS).
- **After that:** the phases that the next phase unblocks, and which can run in parallel (from the `**Parallel:**` line and the Blocked by column).
- **Open questions:** only the O-ids that block the next phase: those the phase's PLAN section or Phases row names, or whose text names one of its R-ids. When none do, one line: `None blocking.`

Done when you have one next phase (or know every phase is `✅`), one next action, the phases it unblocks and the blocking O-ids.

### 3. Write the file

Write `docs/JUMPPOINT.md` from the skeleton, replacing the whole file:

- **Project name:** from the PLAN title (`# <Project>: Plan`), or REQUIREMENTS' title if there's no PLAN.
- **`_Last updated_`:** today's date.
- **Next:** fill the three bullets as the skeleton shows: phase tag, what blocks it, the R-ids from its Phases row, the link `[PLAN.md § NN](PLAN.md#<anchor>)` where the anchor is the heading `NN: Name` lowercased with spaces as hyphens and punctuation dropped (`01: Foundation` → `01-foundation`), and the phase doc link if the folder exists.
- **Read rules and Update rules:** copy them from the skeleton as they are. They are the generated form of CONVENTIONS and the templates' Rules headers. Change a line only if CONVENTIONS now says something different, and never add one that isn't there.
- **The docs:** the skeleton's rows; in the `phases/NN-slug/` row, say which phase folders exist now and how far along they are (one short clause).

Links are relative to `docs/`. Link only to files that exist.

Done when `docs/JUMPPOINT.md` is rewritten whole from the skeleton, with today's date.

### 4. Check and report

- `wc -l docs/JUMPPOINT.md` is at most 100. If not, shorten Next and The docs; never drop a heading or a rule.
- Every link target exists (for each `](path)`, test the path under `docs/`; for a `#anchor`, grep the target's headings).
- The `##` headings are the skeleton's, in order.

Fix any failure before you finish. Then reply with one line: `JUMPPOINT updated: next is phase NN <Name>, <next action in a few words>.` When run in a subagent for a writing skill, that line is the whole result. Done when all three checks pass and the one line is sent.
