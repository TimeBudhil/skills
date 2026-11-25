---
name: to-phase-doc
description: Write a phase's buildable spec, docs/phases/NN-slug/phase.md, from that phase's PLAN section, its requirement rows and decisions, the glossary and the code. Use when the user wants a phase doc, spec or design for a phase of docs/PLAN.md, or runs /to-phase-doc with a phase number.
---

# To Phase Doc

_Adapted from Matt Pocock's to-spec (MIT, mattpocock-skills). Kept: its section structure, synthesis without an interview for what's already decided, the seam check, and the no-paths-or-code rule. Replaced: tracker publishing (the output is the phase doc file) and conversation-only input (the input is the docs and the code)._

Turn one phase of `docs/PLAN.md` into `docs/phases/NN-slug/phase.md`. Don't interview the user about what's already decided: synthesize it from the docs. Ask only to check the test seams.

## The doc you write

Its format is `${CLAUDE_PLUGIN_ROOT}/templates/PHASE.md`. The layout, ID rules and status tags are in `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md`. Read both before step 1. They own the headings, the meta line and what goes in each section. If they and this file disagree on the doc's shape, they win.

## Reading budget

This skill must stay cheap (N1.3). Read in exactly this way:

- **`docs/JUMPPOINT.md`**, if it exists: read it first and follow its read rules.
- **`docs/PLAN.md`**: only the Phases table and this phase's `## NN:` section. Grep for them (`grep -n '^| NN |' docs/PLAN.md`, then read the section's line range); never read the whole file.
- **`docs/REQUIREMENTS.md`**: never read it whole, never `cat` it. Grep it by ID only:
  - the phase's capabilities and their children: `grep -nE '^\| R7(\.| )' docs/REQUIREMENTS.md`, one grep per R-id;
  - the N rows the phase checks, the same way;
  - every D-id the R rows, the PLAN section or the code point to, and every decision whose text names this phase's skills or R-ids: `grep -nE '^- \*\*D[0-9]+:' docs/REQUIREMENTS.md` lists the one-line decisions, which are short enough to scan.
- **`docs/GLOSSARY.md`**: read it whole. Use its terms throughout.
- **`docs/HISTORY.md`**: grep only, by ID, and only when a decision's why changes what you'd write.
- **The codebase**: explore what this phase touches: existing modules, interfaces, tests and prior art for its checks.
- **Other phase docs**: read one sibling `phase.md` only if you need to see how an earlier phase applied a shared decision.

## Process

### 1. Find the phase

The user names a phase number. From the Phases table take its name, R-ids, N-ids, blockers and status. The folder is `docs/phases/NN-slug/`, where slug is the phase name in lowercase words joined by hyphens. If a folder for this number already exists with a different slug, use the existing folder and tell the user.

Done when you have the phase's row, its PLAN section and its folder path.

### 2. Gather

Read what the reading budget allows. From it, list:

- every R child of the phase's capabilities, with its acceptance criterion;
- every D-id that settles how this phase is built;
- the glossary terms the phase uses;
- what already exists in the code, and the existing test seam, if any.

Done when every R child of the phase maps to something you will say in the doc.

### 3. Check the seams

Propose the test seams: the public boundary each check runs at, and what it catches and misses. Prefer an existing seam (a decision may already fix one); use the highest seam possible; the fewer the better. Ask the user to confirm them in one question, with your proposal as the recommended answer.

Done when the user has confirmed or corrected the seams.

### 4. Write

Write `phase.md` from the template's skeleton:

- **Meta line:** the R-ids the phase closes and the N-ids it checks, exactly as the PLAN row lists them; every D-id the doc names; the PLAN row's blockers and status; today's date.
- **User Stories:** a long, numbered list that covers every R child and every edge of it (errors, empty states, re-runs). Tag each story with the R-id or N-id it serves, where one fits.
- **Implementation Decisions:** how the phase is built, naming the D-id each choice rests on. No file paths and no code, except a snippet a prototype produced that states a decision more precisely than prose (mark where it came from). If the phase adapts outside work, say what's kept, replaced and added.
- **Testing Decisions:** the seams the user confirmed, the fixtures, one check per R or N acceptance criterion, the PLAN section's "Done when" as the phase's acceptance check, and prior art.
- **Out of Scope:** what this phase doesn't do, naming the phase, S-id or X-id that covers it instead.

Done when the file has every template heading in order, the meta line matches the PLAN row, and every D-id the doc names is a decision line in REQUIREMENTS.

### 5. Hand off

Tell the user the path, the story count and any decision you leaned on that felt thin. Then offer to run update-jumppoint so JUMPPOINT points to the new phase doc.
