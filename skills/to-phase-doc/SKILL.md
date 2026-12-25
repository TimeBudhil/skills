---
name: to-phase-doc
description: Write a phase's buildable spec, docs/phases/NN-slug/phase.md, from that phase's PLAN section, its requirement rows and decisions, the glossary and the code. Use when the user wants a phase doc, spec or design for a phase of docs/PLAN.md, or runs /to-phase-doc with a phase number.
---

# To Phase Doc

_Adapted from Matt Pocock's `to-spec` skill (MIT; see README § NOTICE and LICENSE). Kept: its section structure, synthesis without an interview for what's already decided, the seam check, and the no-paths-or-code rule. Replaced: tracker publishing (the output is the phase doc file) and conversation-only input (the input is the docs and the code). Added: inline questions for missing decisions, recorded as D-ids (D14); a short Behaviours list of edge cases where its long list of use cases was (D59)._

Turn one phase of `docs/PLAN.md` into `docs/phases/NN-slug/phase.md`. Don't interview the user about what's already decided: synthesize it from the docs. Ask only to check the test seams and to settle decisions nobody has made yet.

**Several phases:** when the user names more than one phase (`04 05`, `04-05`, "all unstarted"), run steps 1 and 2 for each, ask every guard, seam and decision question for all of them together in step 3, then write each doc. One doc per phase; a refused phase doesn't stop the others.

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
- **`docs/VISUAL-IDENTITY.md`**: read it whole only when it exists and the phase touches UI (its R rows or PLAN section name a screen, page, view or component). Otherwise skip it; it's optional (R18.2, R18.3), so a missing file never stops the run.
- **`docs/flows/`**, when it exists: grep the flow files for each of the phase's R-ids (`grep -rn 'R7\.2\b' docs/flows/`) and read only the matching F-step lines (`F<n>.<m>`) and their flow's title; never read a flow file whole (R21.6).
- **`docs/HISTORY.md`**: grep only, by ID, and only when a decision's why changes what you'd write.
- **The codebase**: explore what this phase touches: existing modules, interfaces, tests and prior art for its checks.
- **Other phase docs**: read one sibling `phase.md` only if you need to see how an earlier phase applied a shared decision.

**Free-text answers:** when the user answers a question with `/huh`, `/wait-what` or `?`, follow `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Free-text answers.

## Process

### 1. Find the phase

The user names a phase number. From the Phases table take its name, R-ids, N-ids, blockers and status. The folder is `docs/phases/NN-slug/`, where slug is the phase name in lowercase words joined by hyphens. If a folder for this number already exists with a different slug, use the existing folder and tell the user.

**Guards**, checked before anything else for this phase:

- **Done** (status `✅`, or no `## NN:` section because it's archived): refuse. Say why, and write nothing for it.
- **Started** (any task in its `tasks/` folder isn't `⬜`; grep `**Status:**`): warn that the phase is in flight and that its tasks were built against the current doc. Write only if the user says to.
- **Its `phase.md` already exists and tasks exist:** ask before rewriting it (recommend keeping it unless the user asked for a rewrite). Without tasks, say you're replacing it and go on.

Done when you have the phase's row, its PLAN section and its folder path, and every guard has passed or been answered.

### 2. Gather

Read what the reading budget allows. From it, list:

- every R child of the phase's capabilities, with its acceptance criterion;
- every D-id that settles how this phase is built;
- the glossary terms the phase uses;
- what already exists in the code, and the existing test seam, if any;
- the F-steps that name the phase's R-ids, and, only when it exists and the phase touches UI, VISUAL-IDENTITY (both from the reading budget).

**Missing decisions.** A decision is missing when the phase's behaviour, the lines you'd write under Behaviours included, needs a choice between real alternatives (a name, a protocol, an order, a default, what happens on an error) and no D-id, requirement row or existing code settles it. Every one found becomes a question in step 3. Don't write a choice into the doc on a guess, and don't call one "an existing convention" unless you can point to the doc or code that says so.

Done when every R child of the phase maps to something you will say in the doc, and every choice you'll write is either settled (by a D-id, R row or code you can name) or on your list of missing decisions.

### 3. Ask

Ask in one round:

- **Seams:** propose the test seams: the public boundary each check runs at, and what it catches and misses. Prefer an existing seam (a decision may already fix one); use the highest seam possible; the fewer the better.
- **Missing decisions:** one question each, with the alternatives and your recommendation and its reason.

Multiple-choice questions go through `AskUserQuestion`, up to 4 per call, the recommended option first with "(Recommended)" at the end of its label. If it isn't available, ask numbered text questions worded so "yes" accepts your recommendation.

Then record every answered decision **before writing any phase doc**, by the rules in CONVENTIONS.md:

1. **Next free D-id:** by CONVENTIONS.md § IDs (next free ID).
2. **REQUIREMENTS:** append one line per decision to the decisions section, in the REQUIREMENTS template's format. Find the section by grep and edit there; don't read the whole file.
3. **HISTORY:** append one entry, without reading the file, headed `## YYYY-MM-DD: Decisions for phase NN (<D-ids>)`, with one line per D-id in CONVENTIONS.md § HISTORY entries shape.

A decision the user declines to make becomes an open question (next free O-id in REQUIREMENTS), and the doc names the O-id where the choice is needed.

Done when the user has confirmed or corrected the seams, and every missing decision has a D-id line in REQUIREMENTS and one HISTORY line, or an O-id.

### 4. Write

Write `phase.md` from the template's skeleton:

- **Meta line:** the R-ids the phase closes and the N-ids it checks, exactly as the PLAN row lists them; every D-id the doc names; the PLAN row's blockers and status; today's date.
- **Behaviours:** a short list of the edge cases the R rows don't already state (errors, empty states, re-runs), one line each, naming its R-id. Don't restate a row or its acceptance criterion. When the rows cover every edge, write `_None._`.
- **Implementation Decisions:** how the phase is built, naming the D-id each choice rests on. No file paths and no code, except a snippet a prototype produced that states a decision more precisely than prose (mark where it came from). If the phase adapts outside work, say what's kept, replaced and added.
- **Testing Decisions:** the template's `**Label:**` bullets with their exact text, in order (D-ids and notes go after the colon, never in the label): the seams the user confirmed, the fixtures, one check per R or N acceptance criterion, the PLAN section's "Done when" as the phase's acceptance check, and prior art.
- **Flows and look:** in Implementation Decisions, cite by ID every F-step the flow grep found (`F<n>.<m>`), next to the choice it shapes; and for a UI phase, only when VISUAL-IDENTITY exists, name it as the source of the screens' tokens and layout. When neither exists, say nothing about them.
- **Out of Scope:** what this phase doesn't do, naming the phase, S-id or X-id that covers it instead.

Every decision the doc states is a D-id. Explaining how a D-id is applied is fine; a new choice between alternatives is not, so go back to step 3 for it. Name only this project's IDs: if you cite another project's decisions or issues, describe them in words.

Done when the file has every template heading in order, the meta line matches the PLAN row, and every D-id the doc names is a decision line in REQUIREMENTS.

### 5. Hand off

For each phase, tell the user the path (or why it was refused), the number of behaviours and the D-ids you added. Then follow the offer protocol in `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` (§ Offer protocol): ask the user whether to update JUMPPOINT now, and only on a yes run update-jumppoint in a subagent. Never write `docs/JUMPPOINT.md` yourself. Done when the user has every phase's path, number of behaviours and new D-ids, and has answered the offer (on a yes, update-jumppoint has run).
