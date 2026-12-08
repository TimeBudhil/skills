---
name: stretch
description: List the project's live Stretch items (S-ids) from REQUIREMENTS' Stretch section, each with its line and its "why stretch", then hand any the user picks to amend as a Stretch to In-Scope move. Read-only itself. Use when the user runs /stretch, or asks what the Stretch goals, stretch items or deferred ideas are, or wants to promote one into scope.
---

# Stretch

Show the user the Stretch items that are still live, and let them promote some. stretch never writes, edits, moves or deletes a file itself: every promotion is an amend run, so the ID, retirement and HISTORY rules stay amend's (D22).

## The docs you read

- **REQUIREMENTS:** only its `## Stretch` section, through the script below. Never read it whole, and don't open it with Read or cat. If `${CLAUDE_PLUGIN_ROOT}` is empty, the plugin root is the folder two levels above this SKILL.md.

  ```bash
  python3 "${CLAUDE_PLUGIN_ROOT}/skills/stretch/scripts/stretch.py" docs/REQUIREMENTS.md
  ```

  It prints one line per live S item, `- S<n> (line <N>): <name and text> | Why stretch: <reason>`, skipping retired ones, or `No live Stretch items.` Exit 2 means the file or its Stretch section is missing.
- **Nothing else.** Not PLAN, HISTORY, GLOSSARY or phase docs; amend reads what a promotion needs.

**Free-text answers:** when the user answers a question with `/huh`, `/wait-what` or `?`, follow `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Free-text answers.

## Steps

1. **List.** Run the script. On exit 2, show its message and stop (suggest grill-requirements if there's no REQUIREMENTS). Done when you have its output, or you've stopped.
2. **Show.** Reply with every line the script printed, as is: each S-id, its line number, its one line and its why stretch. If it printed `No live Stretch items.`, say exactly that and stop. Done when every live S-id the script named is in your reply, or you've said there are none.
3. **Ask which to promote.** Ask the user which S-ids, if any, to move to In-Scope (with `AskUserQuestion` if it's available, multi-select, plus "none"). Only S-ids from the list count; a retired or unknown one is refused by name. On none, stop. Done when the user has named the S-ids to promote, or none.
4. **Promote through amend.** For each picked S-id, one at a time, run the amend skill as a Stretch to In-Scope move of that S-id (a bucket move is a run of its own). amend asks the rest itself: new capability or child of one, the wording, the acceptance criterion and the why. Pass on only what the user already said; never invent a why. Done when amend has finished for every picked S-id, each reporting `moved S<n> to R<…>`, or the user stopped it.
5. **Report.** For each picked S-id, the new R-id amend gave it and amend's HISTORY heading; any S-id amend refused, with its reason. Done when the user has a line for every picked S-id, or there were none.

## Rules

- **Read-only.** stretch never writes a file. Retiring the S line, the new R-id and the HISTORY entry are all amend's work.
- **Section only.** REQUIREMENTS is read through the script, never whole.
