---
name: prototype
description: Build a throwaway prototype in a gitignored prototypes/ folder to answer one design question, then record the verdict as a D-id plus a HISTORY line, or one HISTORY line. The logic branch is also the proof-of-concept flow. Use when the user runs /prototype, wants to sanity-check whether a state model or logic feels right, wants a proof of concept or spike, or wants to explore what a UI should look like.
---

# Prototype

_Adapted from Matt Pocock's `prototype` skill (MIT; see README § NOTICE and LICENSE). Kept: the two branches ([LOGIC.md](LOGIC.md) and [UI.md](UI.md)) and the rules that apply to both. Replaced: keeping the prototype on a separate git branch becomes a gitignored prototypes folder (D32), and capturing the answer on a tracker becomes the verdict in REQUIREMENTS and HISTORY (D33). Added: the logic branch named as the proof-of-concept flow (D28), numbered steps with done-when checks, the VISUAL-IDENTITY offer after a UI pick (D34), the to-flows offer (D38) and the JUMPPOINT offer._

A prototype is **throwaway code that answers a question**. The question decides the shape. A proof of concept ("can this work at all?") is a logic prototype; there is no separate spike skill.

## The docs you read and write

- **Formats:** `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` owns the next free ID (§ IDs), the HISTORY entry shape (§ HISTORY entries) and the offer protocol (§ Offer protocol). If `${CLAUDE_PLUGIN_ROOT}` is empty, the plugin root is the folder two levels above this SKILL.md.
- **Vocabulary:** `docs/GLOSSARY.md`, if it exists, so the prototype's labels and the verdict use the project's terms.
- **Decisions:** grep `docs/REQUIREMENTS.md` for the D-ids that touch the question (never read it whole).
- **Writes:** code only inside a prototypes folder; `.gitignore`; then, for the verdict, one HISTORY entry and, when a choice was settled, one D line in REQUIREMENTS § Decisions; on a yes to step 6's offer, `docs/VISUAL-IDENTITY.md`. Nothing else in `docs/` (to-flows writes `docs/flows/` itself, on a yes to step 7's offer).

**Free-text answers:** when the user answers a question with `/huh`, `/wait-what` or `?`, follow `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Free-text answers.

## Rules that apply to both branches

1. **Throwaway from day one, and kept out of git.** A logic prototype lives in `prototypes/<slug>/` at the project root. A UI prototype lives in its own `prototypes/<slug>/` folder inside the app, next to the pages it is for, reached through a throwaway route. Every prototypes folder (and the throwaway route file, when the router needs it outside that folder) is listed in `.gitignore`, so `git status` never shows prototype files. Never edit a tracked file to host a prototype.
2. **Trivial to run.** A UI prototype starts from one command in the project's task runner: `pnpm <name>`, `python <path>`, `bun <path>`, etc. A logic demo is a single HTML file the user double-clicks. Either way, no thinking required to start it.
3. **No persistence by default.** State lives in memory. Persistence is the thing the prototype is _checking_, not something it should depend on. If the question explicitly involves a database, hit a scratch DB or a local file inside the prototypes folder with a clear "PROTOTYPE, wipe me" name.
4. **Skip the polish.** No tests, no error handling beyond what makes the prototype _runnable_, no abstractions. The point is to learn something fast.
5. **Surface the state.** After every action (logic) or on every variant switch (UI), print or render the full relevant state so the user can see what changed.
6. **The verdict is the record.** The prototype folder stays on disk, ignored, as the primary source. What the project keeps in git is the verdict (step 5): the question, what it settled, and the folder that settled it.

## Process

### 1. Pick a branch

Identify which question is being answered, using the user's prompt, the surrounding code, or by asking if the user is around:

- **"Does this logic / state model feel right?" or "can this work at all?"** (a proof of concept) → [LOGIC.md](LOGIC.md). Build a single shareable HTML file (free-play buttons plus tabbed guided walkthroughs) that pushes the state machine through cases that are hard to reason about on paper, and that a non-developer can drive.
- **"What should this look like?"** → [UI.md](UI.md). Generate several radically different UI variations on a single throwaway route, switchable via a URL search param and a floating bottom bar.

The two branches produce very different artifacts, so getting this wrong wastes the whole prototype. If the question is genuinely ambiguous and the user isn't reachable, default to whichever branch better matches the surrounding code (a backend module → logic; a page or component → UI) and state the assumption at the top of the prototype.

Done when the question is written in one sentence and one branch is chosen.

### 2. Make the prototypes folder and ignore it

Pick a short kebab-case `<slug>` for the question. Create the folder rule 1 names for the branch. For each prototypes folder used (and a throwaway route file outside it), add its path to `.gitignore` if no line already covers it; create `.gitignore` if the project has none.

Done when `git check-ignore -q <folder>` succeeds for every prototypes folder used.

### 3. Build it

Follow the chosen branch's Process: [LOGIC.md](LOGIC.md) steps 1–3 or [UI.md](UI.md) steps 1–4, writing only inside the prototypes folder (and the ignored route file).

Done when the prototype runs from one command or one double-click, and `git status --porcelain` lists no file under a prototypes folder.

### 4. Hand it over

Give the user the file path or the URL (with the `?variant=` keys for UI), as the branch's Hand it over step says. Iterate on their feedback: prototypes evolve.

Done when the user has run it and says what it settled, or that it settled nothing but taught them something.

### 5. Record the verdict

Every finished run leaves exactly one HISTORY entry, appended without reading the file, in the shape `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § HISTORY entries sets:

- **A settled choice** (the user picked between real alternatives: a state model, a variant, an approach that works or doesn't): take the next free D-id by § IDs, add its one line to `docs/REQUIREMENTS.md` under `## Decisions` (what was decided, not why), and append an entry headed `## YYYY-MM-DD: Prototype <slug> settled <D-id> (<D-id>)` whose line starts `- **<D-id>:**` and gives the why, the rejected alternatives and the prototype folder's path.
- **A lesson with no choice:** append an entry headed `## YYYY-MM-DD: Prototype <slug> (no IDs)` with one line: the question, what was learned, and the prototype folder's path.

If real code already exists and the user wants the validated logic or winning variant folded in now, rewrite it properly in the real code (the branch's last step says what lifts); otherwise the D-id carries it into a later phase. Leave the prototypes folder where it is.

Done when HISTORY has exactly one new entry naming the prototype folder, and for a settled choice `grep -n '^- \*\*<D-id>:' docs/REQUIREMENTS.md` finds the decision.

### 6. Offer VISUAL-IDENTITY (UI branch only)

Only when the run took the UI branch and the user picked a variant (or a mix of variants) in step 4. VISUAL-IDENTITY is optional (D34): skip this step for a logic run, or when no variant was picked, and never stop because the file is missing. Ask the user one question (with `AskUserQuestion` if it's available): "write the picked look to `docs/VISUAL-IDENTITY.md` now?", or "update" when the file already exists. On no, leave the file as it is.

On a yes, read `${CLAUDE_PLUGIN_ROOT}/templates/VISUAL-IDENTITY.md` and write the doc from its skeleton: every fixed heading, in order; the Principles, Tokens and Layout the picked variant uses, read from its file in `prototypes/<slug>/`; and under How it was picked, the prototype folder, the variant chosen and the D-id (or HISTORY entry) from step 5. When the file exists, replace only the sections the pick changes and bump `_Last updated_`. Then run `wc -l docs/VISUAL-IDENTITY.md`: at most 60 lines (N1.6), or cut it until it is.

Done when the offer was asked after the pick (or the step was skipped for a logic run or no pick) and, on a yes, the doc has every template heading in order, names the D-id, and `wc -l` prints 60 or less.

### 7. Offer to-flows (when a flow was settled)

Only when the run settled a flow: the user agreed the order of screens or states a user (or the system) goes through to reach an end state, for example the steps of a guided walkthrough or the screens a variant links. Otherwise skip this step. Ask the user one question (with `AskUserQuestion` if it's available): "write this flow to `docs/flows/` with to-flows now?" On no, stop here. On a yes, run the to-flows skill with the prototype's `prototypes/<slug>/` folder as its source (its Alone way in). Don't write `docs/flows/` yourself.

Done when the step was skipped because no flow was settled, or the offer was asked and, on a yes, to-flows has run.

### 8. Offer JUMPPOINT

Follow the offer protocol in `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` (§ Offer protocol): ask the user whether to update JUMPPOINT now, and only on a yes run update-jumppoint in a subagent. Never write `docs/JUMPPOINT.md` yourself.

Done when the offer was made and, on a yes, update-jumppoint has run.
