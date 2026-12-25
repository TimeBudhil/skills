---
name: update-jumppoint
description: Rewrite docs/JUMPPOINT.md, the read-first file, from its template - read/update rules, doc index, the next phase with links to its phase doc and R-ids, the open questions that block it, and the next steps with their commands (3–4 AI-generated suggestions from the project's state; the user's pick or own text is the main one). Use when the user runs /update-jumppoint, asks to refresh or regenerate JUMPPOINT, or a writing skill's last step runs it after a yes.
---

# Update Jumppoint

Rewrite `docs/JUMPPOINT.md` so a fresh session knows where things stand after reading only that file. This is the only skill that writes JUMPPOINT. It writes nothing else. The next step isn't fixed: the skill gives 3–4 AI-generated suggestions from the project's state and the user picks one or writes their own (D23, D67). JUMPPOINT holds that main step and the alternatives (D60).

## The doc you write

- `${CLAUDE_PLUGIN_ROOT}/templates/JUMPPOINT.md`: the skeleton and its rules (headings, what each section holds, the 100-line budget).
- `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md`: layout, IDs, status tags.

Read both whole before step 1. If they and this file ever disagree on the doc's shape, they win.

## Process

### 1. Gather the state, cheaply

Read only these, and only the parts named:

- **PLAN:** `docs/PLAN.md`, the title line, the Phases table and the `**Parallel:**` line. Then only the `## NN:` section of the phase you pick in step 2. If there's no PLAN, skip to step 2's rules for the AI-generated suggestions.
- **Open questions:** `docs/REQUIREMENTS.md`, only its `## Open Questions` section (`sed -n '/^## Open Questions/,/^## /p'`). Never the whole file.
- **Phase folders:** list `docs/phases/`.
- **Tasks of the picked phase:** grep `**Status:**` and `**Blocked by:**` in `docs/phases/<NN-slug>/tasks/*.md`. Don't read task files whole.

Don't read HISTORY, GLOSSARY, phase docs or code. The old JUMPPOINT isn't an input: the file is rebuilt, not edited.

Done when you have the Phases table rows, the open O-ids, the folder list, and the picked phase's task status and blocker lines.

### 2. Pick the next phase and suggest next steps

- **Next phase:** the lowest-numbered phase in the Phases table whose status isn't `✅` and whose Blocked by phases are all `✅` (the template's rule). Use the table's tags as written.
- **Recommended step**, from the project's state, first that applies (there's no fixed default, D23):
  - there's no `docs/REQUIREMENTS.md`: propose `grill-requirements`;
  - there's no PLAN (`docs/PLAN.md`): propose `to-plan`;
  - every phase in the Phases table is `✅` (the last phase is done and the next one isn't grilled yet): propose `grill-requirements`, to scope the next round of work;
  - the next phase has no folder under `docs/phases/`: propose `to-phase-doc` on it;
  - the folder has no `tasks/`: propose `to-tasks` on it;
  - there are frontier tasks (status `⬜` and every task in Blocked by is `✅`, or `None`): link each one, then propose `implement-phase` on the phase;
  - every unfinished task is claimed (`🟡`) or `🔵`: say which, with branches, and propose finishing or verifying them;
  - every task is `✅`: the phase is ready to review and archive (see the archive rule in CONVENTIONS); propose `implement-phase` on the phase, which does both.
- **The other suggestions:** 2–3 more steps, so there are 3–4 in all, each in a different direction from the others and possible in this state: finishing or verifying `🔵` or `🟡` tasks (`implement-phase`); starting another unblocked phase (`to-phase-doc`, `to-tasks` or `implement-phase` on it); settling an open question or changing a requirement (`amend`); scoping new work (`grill-requirements`); trying out an idea (`prototype` or `wireframe`). With no `docs/REQUIREMENTS.md`, offer only skills that work without one.
- **Commands:** every suggestion carries the exact command to paste, with its arguments: `/budhilthijm-skills:<skill> <args>`, or the shell command when no skill does the step.
- **After that:** the phases that the next phase unblocks, and which can run in parallel (from the `**Parallel:**` line and the Blocked by column).
- **Open questions:** only the O-ids that block the next phase: those the phase's PLAN section or Phases row names, or whose text names one of its R-ids. When none do, one line: `None blocking.`

Done when you have one next phase (or know every phase is `✅`), 3–4 AI-generated suggested steps with their commands (the recommended one first), the phases it unblocks and the blocking O-ids.

### 3. Ask the user for the next step

One question settles it: the user's pick or own text is the main step, and your other suggestions are the alternatives (D48, D60, D67). Write nothing to `docs/JUMPPOINT.md` before you have the answer.

- **Run in a subagent** (CONVENTIONS § Offer protocol, step 4, or implement-phase's relay): reply with only your suggestions before writing anything, and stop there. The reply is an `AI-generated suggested next steps:` line, then 3–4 numbered lines, `N. <step>: `<command>``, the recommended one first. The calling window asks the user and sends the answer back to you; go on with step 4 when it arrives. Never ask the user yourself and never write on a suggestion alone.
- **Run by hand** (`/update-jumppoint` in the user's own window): ask the user directly, with `AskUserQuestion` if it's available: "What's the next step? (AI-generated suggestions)", the suggestions as the options with their commands, the first recommended, free text allowed. A `/huh`, `/wait-what` or `?` answer follows CONVENTIONS § Free-text answers.
- **The main step:** the suggestion the user picked, or, if they write something else, write the user's answer, not the suggestion, in their words. Give their own text a command too: the skill command that does it, or, when no skill does, their words as a prompt to paste.
- **The alternatives:** the suggestions not picked. When the user's own text replaces every suggestion, it is the main step and the suggestions become the alternatives, at most three: drop the last.

Done when you have the main step and 2–3 alternatives, each with its command.

### 4. Write the file

Write `docs/JUMPPOINT.md` from the skeleton, replacing the whole file:

- **Project name:** from the PLAN title (`# <Project>: Plan`), or REQUIREMENTS' title if there's no PLAN.
- **`_Last updated_`:** today's date.
- **Next:** fill the bullets as the skeleton shows. The **Next action** bullet holds the main step from step 3 and its command (linked where it names a file or task), not your suggestion when they differ. **Alternatives (AI-generated suggestions):** one indented line each, 2–3 lines, each with its command. The phase bullet: phase tag, what blocks it, the R-ids from its Phases row, the link `[PLAN.md § NN](PLAN.md#<anchor>)` where the anchor is the heading `NN: Name` lowercased with spaces as hyphens and punctuation dropped (`01: Foundation` → `01-foundation`), and the phase doc link if the folder exists. When every phase is `✅`, the phase bullet says so instead; Next still holds the main step and the alternatives.
- **Read rules and Update rules:** copy them from the skeleton as they are. They are the generated form of CONVENTIONS and the templates' Rules headers. Change a line only if CONVENTIONS now says something different, and never add one that isn't there.
- **The docs:** the skeleton's rows; in the `phases/NN-slug/` row, say which phase folders exist now and how far along they are (one short clause).

Links are relative to `docs/`. Link only to files that exist.

Done when `docs/JUMPPOINT.md` is rewritten whole from the skeleton, with today's date.

### 5. Check and report

- `wc -l docs/JUMPPOINT.md` is at most 100. If not, shorten Next and The docs; never drop a heading or a rule.
- Every link target exists (for each `](path)`, test the path under `docs/`; for a `#anchor`, grep the target's headings).
- The `##` headings are the skeleton's, in order.

Fix any failure before you finish. Then get the new-window line (D61), from the project root:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/update-jumppoint/scripts/new_window.py"
```

In implement-phase's relay, add `--branch <the phase branch its brief names>`. It prints `New window: …` with the exact gather-jumppoint command, naming the branch when this JUMPPOINT isn't on the default branch yet, and a note to commit first when it's uncommitted there.

Reply with one line that ends with what the script printed, as is: `JUMPPOINT updated (<N> lines): next is phase NN <Name>, <the main step in a few words>. New window: …` When run in a subagent, that line is the whole second reply of the relay. Done when all three checks pass and the one line is sent.
