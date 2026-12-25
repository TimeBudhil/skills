---
name: amend
description: Change a requirement or decision in REQUIREMENTS in place, keeping its ID, move an item between buckets (for example Stretch to In-Scope), queue an idea as a Stretch line, add one child row under a capability, or add a new capability with its first row; append one HISTORY entry with the old text, the new text and the why; then update the unstarted phases and tasks that reference it and flag started ones stale. Use when the user runs /amend with an ID and a change, or asks to change, reword, revise, correct, promote or demote an existing requirement (R, N, S, X), decision (D) or open question (O), to queue, note or park an idea for later, to add a requirement row to an existing capability, or to add a new capability.
---

# Amend

amend changes existing IDs and records what it replaced (and makes three small additions, § Additions), then walks the chain: PLAN, phase docs and task files that reference the ID. An ID never changes, so every reference to it stays valid; a bucket move gives the item a new ID and retires the old one. Every REQUIREMENTS edit goes through one script, so the row and its HISTORY entry are written together:

```bash
A="${CLAUDE_PLUGIN_ROOT}/skills/amend/scripts"
# in-place change
python3 "$A/amend.py" --docs docs \
  --change <ID> "<new text>" [--change <ID> "<new text>" ...] \
  [--criterion <ID> "<new acceptance criterion>"] \
  --why "<the user's reason>" [--rejected "<alternatives the user turned down>"] [--dry-run]
# bucket move (one per run)
python3 "$A/amend.py" --docs docs --move <OLD> <TARGET> --text "<text in the new bucket>" \
  [--name "<name>"] [--new-criterion "<acceptance criterion>"] --why "<reason>" [--dry-run]
# additions
python3 "$A/amend.py" --docs docs --queue --name "<short name>" --text "<one line>" [--dry-run]
python3 "$A/amend.py" --docs docs --add-child <capability> --text "<requirement>" \
  --new-criterion "<acceptance criterion>" --why "<reason>" [--dry-run]
python3 "$A/amend.py" --docs docs --add-capability <R|N> --name "<name>" --text "<requirement>" \
  --new-criterion "<acceptance criterion>" --why "<reason>" [--dry-run]
# references, stale flags, coverage
python3 "$A/propagate.py" --docs docs --ids <ID>[,<ID>...] [--history "<entry heading>" --flag]
```

- **What `<new text>` replaces:** for an R or N child row, the Requirement cell (`--criterion` replaces its Acceptance criterion cell; a Status cell, when the table has one, is kept). For an S, X, D or O line, everything after the bold ID and name. A table cell can't hold a `|`.
- **Bucket moves:** `<OLD>` is an R or N child row or an S or X line. `<TARGET>` is a bucket letter (`R` or `N`: a new capability, `--name` is its title; `S` or `X`: a new line, `--name` is its name) or a capability ID (`R2`, `N1`: its next child). An R or N child needs `--new-criterion`. For an S line, end `--text` with `_Why stretch:_ <reason>`; for an X line, the text is its reason. The script takes the next free ID (counting IDs only HISTORY still has), retires OLD in place as `_Retired <date>: moved to <new ID>._` and adds the new row or line. A new child gets `` `⬜` `` when its table has a Status column, and its capability tag is re-rolled by update-status's roll-up rule; no other tag moves.
- **What amend.py writes:** first one HISTORY entry, appended without the agent reading the file, in the shape `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § HISTORY entries sets; then REQUIREMENTS and its `_Last updated:_` date. Its last output line is `history: <entry heading>`; the line before it is `moved <OLD> to <new ID>` for a move, `queued <new ID>`, `added <new ID>` or `added <capability> (<child>)` for an addition.
- **What propagate.py does:** greps the IDs across PLAN and `docs/phases/` (a child also matches its bare capability, and a capability its children, and a range such as `D1–D4` its members; `R1.1` never matches `R1.10`) and prints one line per affected item, `update …` for unstarted ones and `stale …` for started or claimed ones, then `coverage:` lines (to-plan's rule: every live In-Scope R-id in exactly one PLAN phase, and no retired R-id left in an unstarted phase; a built, `🔵` or `✅`, row in no phase of its own counts under the phase that lists its capability's other children (D64), and a capability whose live rows are all built needs no phase). With `--flag` it confirms HISTORY has the entry heading, then writes the stale flags (CONVENTIONS § Stale flags) and prints `flagged …`. It never edits an unstarted doc; you do.
- **Started or claimed:** a phase is started when its PLAN row, its meta line or any of its tasks is anything but `` `⬜` ``; a task when its Status line is. Same rule as to-plan's re-planning.
- **Exit 2** is a refusal (unknown ID, no why, no HISTORY, a `|` in a cell, a move or child it can't make) and writes nothing. Show it to the user.

## The docs you read

- **REQUIREMENTS:** only the rows you amend, by grep (`grep -nE '^\| R3\.2 \||^- \*\*D4[:*]' docs/REQUIREMENTS.md`). Never read it whole.
- **HISTORY:** never read it whole (N1.2). When the user asks why an ID is the way it is, grep it by ID (`grep -n 'D4' docs/HISTORY.md`).
- **PLAN, phase docs, task files:** only the ones propagate.py lists, and in PLAN only the lines that name the ID and the phase sections it lists.
- **GLOSSARY:** whole, when the new wording may introduce a term (step 9).

**Free-text answers:** when the user answers a question with `/huh`, `/wait-what` or `?`, follow `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Free-text answers.

## Steps

1. **Take the input.** One or more IDs and the change the user wants. IDs that change together go in one run, so they share one HISTORY entry. A bucket move is a run of its own. A queued idea, a new child row or a new capability has no ID yet: follow § Additions instead. Done when every ID is named, and for a move the target bucket or capability, or you've gone to § Additions.
2. **Read the rows.** Grep each ID's row or line. An ID with no row, a capability heading (`R3`, not `R3.2`) or a retired row isn't amended or moved: say so and stop for that ID. A whole capability moves child by child. D and O have no bucket and don't move. Done when each ID's current row or line is in front of you, or you've told the user why that ID stops.
3. **Draft the new wording and show the blast radius.** Write the new text in the row's own style (one behaviour per R or N child, one line per decision). For a move into R or N, ask whether it's a new capability or a child of an existing one. Run amend.py with `--dry-run` (it prints the old and new lines, and a move's new ID) and propagate.py with the IDs, no `--flag` (old and new ID for a move). Show the user both: the new wording, as in § Showing drafted wording, and every phase and task that will be updated or flagged. Ask them to approve or correct the wording (with `AskUserQuestion` if it's available). Done when the user has approved the exact text you'll write.
4. **Get the why.** If the user gave no reason, ask for one. Never write a why the user didn't give, and never run without one: the script refuses an empty `--why`. Add `--rejected` only when the user named alternatives they turned down. Done when you have the user's own reason.
5. **Write.** Run amend.py once with the approved text, without `--dry-run`. Done when it exits 0.
6. **Confirm the entry and flag started items.** Run propagate.py with the same IDs (old and new for a move), `--history "<heading>"` (the heading amend.py printed) and `--flag`. It first checks HISTORY has that heading and refuses (exit 2, nothing flagged) if not: then stop and tell the user. Started and claimed docs are never rewritten here, not even their ID lists: the flag tells whoever resumes what to reconcile. Done when every `stale` item reads `flagged` or `already flagged`. A `no phase doc to flag` line goes to the user in the report.
7. **Update unstarted items.** For each `update` line, edit that doc so it matches the change, and nothing else in it:
   - **Reworded ID:** fix text in the doc that restates the old wording or now contradicts it (behaviours, decisions, What to build, checklist items, PLAN's Closes words). A doc that only names the ID needs no edit.
   - **Retired or moved-out R-id:** remove it from unstarted PLAN rows and Closes lines, phase meta lines and task Covers lines (to-plan § Re-planning). A task left covering nothing is the user's call: tell them; don't delete it.
   - **PLAN Not planned:** drop or reword the line for an S-id that left Stretch, or add one for a new S-id.
   - **A new phase doc text or task is needed** (new behaviours, new tasks): don't write them; tell the user to re-run to-phase-doc or to-tasks for that phase.
   Done when every `update` item is edited or reported as needing no edit.
8. **Apply the coverage rule.** Re-run propagate.py without `--flag` and read its `coverage:` lines. Any line but `coverage: ok` means an R-id with work to do was added or removed: place or remove it by to-plan's re-planning rules (`${CLAUDE_PLUGIN_ROOT}/skills/to-plan/SKILL.md` § Re-planning). A new R-id goes into an unstarted phase or a new one with the next free phase number, never into a started or done phase; ask the user which, then edit PLAN in place (the Phases row and that phase's Closes line, plus the phase doc's meta line if its folder exists, and tell the user that phase doc needs to-phase-doc re-run). A problem that only sits in a frozen phase is reported, not fixed. Done when the coverage line is `coverage: ok`, or every remaining line is a frozen-phase problem you reported.
9. **GLOSSARY.** Always do this step, even for a one-word change. If the new wording uses a project-specific word that GLOSSARY doesn't have, add a row by the rules in `${CLAUDE_PLUGIN_ROOT}/templates/GLOSSARY.md`. Done when every new term has a row, or there were none.
10. **Report.** Each amended or moved ID with its new text (and new ID), the HISTORY entry heading, each doc updated, each doc flagged stale, where a new R-id went, and anything left for the user (frozen-phase coverage problems, tasks covering nothing, phase docs or tasks to regenerate). Done when the user has every item on that list.
11. **Offer JUMPPOINT.** Follow the offer protocol in `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` (§ Offer protocol): ask the user whether to update JUMPPOINT now, and only on a yes run update-jumppoint in a subagent. Never write `docs/JUMPPOINT.md` yourself. Done when the user answered and, on a yes, update-jumppoint has run.

## Showing drafted wording

Every time you show wording you drafted (a reword, a move, a child row, a capability), print it under this label, word for word (`CONVENTIONS.md` § AI-generated suggestions), in place of any heading of your own:

```text
AI-generated suggestion for <ID>:
- Requirement: <text>
- Acceptance criterion: <criterion>
```

A new capability adds a `- Capability: <name>` line first. A decision, or an S or X line, has its one line in place of the two. A queued idea isn't shown first: it is the user's own.

## Additions

Each is a run of its own.

### A queued idea

The user wants an idea noted for later, not worked on. Ask nothing about scope, wording, acceptance or why, and don't investigate it.

- Write its name (a few words) and one line from what the user said, adding nothing.
- Run amend.py with `--queue`. The script marks the line `_Why stretch:_ queued idea.` and its HISTORY entry says it was added without investigation.
- Then run step 6 (the new S-id, no `--flag`), add the PLAN Not planned line as step 7 says, and finish with steps 9–11.

### A new child row

One new behaviour under an existing capability. Behaviour that no existing capability covers is § A new capability.

- Draft the requirement (one behaviour) and its acceptance criterion in the capability's own style. Without a criterion there is no row: ask for one.
- Run amend.py with `--add-child <capability>` and `--dry-run`, show the user the new ID and text, as in § Showing drafted wording, and get their approval and their why (step 4).
- Run it without `--dry-run`. It takes the next free child ID, starts the row at `` `⬜` `` and rolls the capability's tag up again. A retired or unknown capability, or a missing criterion, is refused and nothing is written.
- Then continue from step 6 with the new ID; step 8 places it in a phase.

### A new capability

Behaviour that no existing capability covers, with its first child row. A larger scope, with several capabilities still to be pinned down, is grill-requirements' work.

- Draft the capability's name (a few words), its first requirement (one behaviour) and the acceptance criterion. Without a criterion there is no row: ask for one.
- Run amend.py with `--add-capability R` (`N` for a quality bar) and `--dry-run`, show the user the new IDs, name and text, as in § Showing drafted wording, and get their approval and their why (step 4).
- Run it without `--dry-run`. It takes the next free number, counting retired ones, and starts the row at `` `⬜` ``. A missing name, requirement, criterion or why is refused and nothing is written.
- Then continue from step 6 with both new IDs; step 8 places the capability in a phase. More rows go in by § A new child row.

## When tweak runs amend

tweak calls amend for what its code change rewords or adds (D57): a row, a child row or a new capability. The steps above apply, with these exceptions. tweak has the finished code and may have the user's why from their request, so ask only for what's still missing. The text still needs approval: unless the user has already approved these exact words, requirement and criterion, show them as in § Showing drafted wording and wait before writing.

- **Always:** skip step 11. There is no JUMPPOINT offer.
- **A reword:** tweak has already previewed it (amend.py `--dry-run`, propagate.py without `--flag`) and shown the user the new words and every phase and task to be updated or flagged, so step 3 doesn't ask again. If the words to write differ from the ones they approved, show the new words with that list and wait. Step 6 still flags the started work that relies on the row, and step 7 updates the unstarted docs.
- **A new child row or capability:** skip steps 6, 7 and 8. It changes no existing text and the behaviour is already built, so it writes no stale flag, and PLAN isn't edited: once tweak has tagged the row, the coverage rule counts it under the phase that holds its capability, or needs no phase for a fully built capability (D64).

A row the user adds by hand is flagged and placed as § Additions says.

## Rules

- **Never renumber or reuse an ID.** amend changes text, never the ID; a move takes the next free ID.
- **Old text always goes to HISTORY.** Edit REQUIREMENTS only through the script, never by hand.
- **Started work is flagged, never rewritten.** A started or claimed phase doc or task file gets only the stale-flag line; its PLAN row and section stay byte for byte.
- **Status tags aren't amend's.** The script keeps a row's tag; tags move only through update-status (a new child's `` `⬜` `` and its capability's re-roll use update-status's rule). Stale flags aren't status: update-status leaves them, and the user or the next implement-phase run deletes one after reconciling.
