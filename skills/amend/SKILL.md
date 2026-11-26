---
name: amend
description: Change a requirement or decision in REQUIREMENTS in place, keeping its ID, and append one HISTORY entry with the old text, the new text and the why. Use when the user runs /amend with an ID and a change, or asks to change, reword, revise or correct an existing requirement (R, N, S, X), decision (D) or open question (O).
---

# Amend

amend changes the text of existing IDs and records what it replaced. The ID never changes, so every reference to it stays valid. Every edit goes through one script, so the row and its HISTORY entry are written together:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/amend/scripts/amend.py" --docs docs \
  --change <ID> "<new text>" [--change <ID> "<new text>" ...] \
  [--criterion <ID> "<new acceptance criterion>"] \
  --why "<the user's reason>" [--rejected "<alternatives the user turned down>"] [--dry-run]
```

- **What `<new text>` replaces:** for an R or N child row, the Requirement cell (`--criterion` replaces its Acceptance criterion cell; a Status cell, when the table has one, is kept). For an S, X, D or O line, everything after the bold ID and name. A table cell can't hold a `|`.
- **What the script writes:** first one HISTORY entry, appended without reading the file, in the shape `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § HISTORY entries sets (one `**<ID>:**` line with the new text and the why, one `**<ID> old text:**` line per ID); then the rows in REQUIREMENTS and its `_Last updated:_` date. Its last output line is `history: <entry heading>`.
- **Exit 2** is a refusal (unknown ID, no why, no HISTORY, a `|` in a cell) and writes nothing. Show it to the user.

## The docs you read

- **REQUIREMENTS:** only the rows you amend, by grep (`grep -nE '^\| R3\.2 \||^- \*\*D4[:*]' docs/REQUIREMENTS.md`). Never read it whole.
- **HISTORY:** never read it whole (N1.2). When the user asks why an ID is the way it is, grep it by ID (`grep -n 'D4' docs/HISTORY.md`).

## Steps

1. **Take the input.** One or more IDs and the change the user wants. IDs that change together go in one run, so they share one HISTORY entry. Done when every ID is named.
2. **Read the rows.** Grep each ID's row or line. An ID with no row, a capability heading (`R3`, not `R3.2`) or a retired row isn't amended here: say so and stop for that ID. A move between buckets (for example, Stretch to In-Scope) isn't an in-place edit: say amend doesn't handle bucket moves yet and stop.
3. **Draft the new wording and confirm it.** Write the new text in the row's own style (one behaviour per R or N child, one line per decision). Run the script with `--dry-run` and show the user its old and new lines. Ask them to approve or correct the new wording (with `AskUserQuestion` if it's available). Done when the user has approved the exact text you'll write.
4. **Get the why.** If the user gave no reason for the change, ask for one. Never write a why the user didn't give, and never run without one: the script refuses an empty `--why`. Add `--rejected` only when the user named alternatives they turned down.
5. **Write.** Run the script once with the approved text, without `--dry-run`. Done when it exits 0.
6. **Confirm the entry.** Grep HISTORY for the heading the script printed (`grep -nF '<heading>' docs/HISTORY.md`). If it isn't there, stop and tell the user.
7. **Report.** Each amended ID with its new text, and the HISTORY entry heading.

## Rules

- **Never renumber or reuse an ID.** amend changes text, never the ID.
- **Old text always goes to HISTORY.** Edit REQUIREMENTS only through the script, never by hand.
- **Status tags aren't amend's.** The script keeps a row's tag; tags move only through update-status.
