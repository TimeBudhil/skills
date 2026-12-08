---
name: merge-docs
description: Merge two doc sets (for example a monorepo's backend/docs and frontend/docs) into one standard set at the repo root docs/. It checks first and asks (is each source in the pack's layout, are phases live, what each JUMPPOINT says), restructures a source that isn't in the layout, asks which set keeps its IDs, renumbers the other set's IDs and phases with a script that writes the old-to-new map to HISTORY, then asks about each GLOSSARY term the two sets define differently. Use when the user runs /merge-docs, or asks to merge, combine or unify two projects' or subprojects' docs.
---

# Merge docs

Merge two doc sets into one at the repo root `docs/` (D35). One set keeps its IDs; the other's R, N, S, X, D, O and F ids and phase numbers move to the next free numbers, and every reference in its docs, phases and tasks is rewritten (D25, D50). You check first and ask, and the user has the final say on every check (D51). Nothing changes until the user has answered. One script does the renumbering and the merge:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/merge-docs/scripts/merge_docs.py" --root . \
  --keep <set that keeps its IDs> --move <set whose IDs move> [--rename-branches]
```

- **What it does:** builds the merged set in a staging folder (same-named docs merged by `## ` section, the kept text first; HISTORY gets both sets' entries interleaved by date, the moved ones with their new IDs, as CONVENTIONS § HISTORY entries' merge-docs exception sets), appends one HISTORY entry with the full old-to-new map, confirms it by grep, and only then renames branches (with `--rename-branches`), puts the set at `docs/` and deletes both sources (N6.3).
- **What it prints:** `merged into <root>/docs: …`, then one `old -> new` line per renumbered ID, phase and branch.
- **What it leaves to you:** JUMPPOINT is the kept set's, unchanged, so it's stale after the merge (step 8 refreshes it). GLOSSARY rows are merged as they are, so a term the two sets define differently has two rows (step 6).
- **Exit 1** is a refusal (a source with no `REQUIREMENTS.md`, a root `docs/` that is neither source, both sets with the same phase folder under `--rename-branches`, a failed HISTORY write) and leaves both sources in place. Show it to the user.

## The docs you read

- **Each source's JUMPPOINT:** whole, in step 2. It's the read-first file; you only report what it says.
- **Each source's PLAN:** only its Phases table (`grep -n '^| [0-9][0-9] |' <set>/PLAN.md`), and the Status lines of its tasks (`grep -rn '\*\*Status:\*\*' <set>/phases`).
- **REQUIREMENTS:** never read it whole (N1.3); to count IDs, grep (step 4).
- **HISTORY:** never read HISTORY, in a source or the merged set (N1.2); the script appends and confirms its entry, and you grep it only for the map heading.
- **The merged GLOSSARY:** only its clashing rows, by grep (step 6).
- **IDs, layout, HISTORY entry shape:** `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md`. If `${CLAUDE_PLUGIN_ROOT}` is empty, the plugin root is the folder two levels above this SKILL.md.

**Free-text answers:** when the user answers a question with `/huh`, `/wait-what` or `?`, follow `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Free-text answers.

## Process

### 1. Find the two sets

Take the two doc folders the user names (paths from the repo root, such as `backend/docs` and `frontend/docs`). If they named none, list the candidate `docs/` folders below the repo root (`find . -name docs -type d -not -path '*/.*' -not -path '*/node_modules/*'`) and ask which two. Run every command from the repo root.

Done when you have exactly two source folders, neither inside the other.

### 2. Check, then ask

Change nothing in this step: no file, no branch. Gather each finding, show them all, then ask.

- **Layout:** for each source, run restructure's layout check on its subproject folder (the folder that holds the `docs/` folder): `python3 "${CLAUDE_PLUGIN_ROOT}/skills/restructure/scripts/inventory.py" --layout <subproject>`. `standard` means the source is in the pack's layout; anything else names what's missing or outside.
- **Live phases:** a phase is live when its Phases table row is anything but `` `✅` ``, or a task Status line under it is `` `🟡` `` or `` `🔵` ``. List them per set with their branches: `git branch --list 'phase/*'` and `git worktree list`.
- **JUMPPOINT state:** for each source, read its `JUMPPOINT.md` (if it has one) and say what next step it names. The merged set keeps the kept set's JUMPPOINT until step 8 refreshes it, so both Next lines go stale.
- **Safety:** `git status --porcelain` for each source. An uncommitted, untracked or ignored file there is named: the merge deletes the sources and git is how they're recovered. A root `docs/` that is neither source is named too: the script refuses it, so it must be moved first.

Show the findings, then ask (with `AskUserQuestion` if it's available, one question each; the user has the final say on each, whatever you recommend):

- **For each source not in the layout:** "Restructure `<subproject>` first?" (recommended yes). The merge takes only sets in the pack's layout (R19.2), so a no stops the run.
- **If any phase is live:** "Renumber the live phases with their branches, keep the old branch names, or stop and finish them first?" Renaming branches is recommended when the moved set has live phases. Name every branch that would be renamed.
- **JUMPPOINT:** "Both JUMPPOINTs will be replaced by one refreshed at the end; go on?" (recommended yes).
- **Safety findings:** whether to go on anyway.

Done when every finding was shown and every question answered, and still nothing is changed.

### 3. Restructure a source not in the layout

For each source the user agreed to restructure, run the `restructure` skill (the Skill tool) with that subproject folder as its project root (`cd <subproject>` for its commands), in its merge-docs mode: tell it the set is about to be merged, so it follows `${CLAUDE_PLUGIN_ROOT}/skills/restructure/SKILL.md` § Run by merge-docs and stops after its Check. This skill's Offer JUMPPOINT step makes the one offer for the merged set. If the user declined a restructure in step 2, stop here and say `/merge-docs` runs again once the set is in the layout.

Done when `inventory.py --layout <subproject>` prints `standard` for both sources.

### 4. Ask which set keeps its IDs

Count each set's IDs: `grep -rhoE --exclude=HISTORY.md '\b[RNSXDOF][0-9]+(\.[0-9]+)*\b' <set> | sort -u | wc -l` (HISTORY left out, N1.2), plus its phase folders. Ask which set keeps its IDs (with `AskUserQuestion` if it's available), the larger one first with "(Recommended)" and both counts in the options (D50). The other set's IDs and phase numbers move. Never skip the question, even when the user gave the answer earlier: ask it here, then take the answer.

Done when the question was asked and the user has picked the kept set.

### 5. Merge

Run the script with the kept and moved sets from step 4:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/merge-docs/scripts/merge_docs.py" --root . --keep <kept set> --move <moved set>
```

Add `--rename-branches` only when the user said yes to renumbering the live phases with their branches in step 2. On exit 1, show the refusal and stop: both sources are still there.

Then check: `grep -n 'merge-docs merged' docs/HISTORY.md` finds the map heading, both source folders are gone (`ls <set>` fails), and `docs/` holds `REQUIREMENTS.md`, `GLOSSARY.md` and `HISTORY.md`. Show the user the counts the script printed (IDs, phases, branches renamed).

Done when the script exited 0 and all three checks pass.

### 6. Ask about each clashing GLOSSARY term

List the terms with more than one row in the merged GLOSSARY:

```bash
awk -F'|' '/^\| / && $2 !~ /^ *Term *$/ {gsub(/^ +| +$/, "", $2); print $2}' docs/GLOSSARY.md | sort -f | uniq -di
```

Ask one question per term, one term at a time (with `AskUserQuestion` if it's available): show both rows and offer to keep the first meaning, keep the second, write one meaning that covers both, or split it into two named terms (say `User (API)` and `User (web)`). Then edit GLOSSARY so it has one row per term, by the rules in `${CLAUDE_PLUGIN_ROOT}/templates/GLOSSARY.md`. Ask each term once; don't batch them into one question. Never skip a question, even when the user gave an answer earlier (say "keep the backend meaning"): show the term's two rows and ask it here, then take the answer.

Done when each clashing term was asked in its own question and the command above prints nothing.

### 7. Report

Tell the user: which set kept its IDs, how many IDs and phases moved (and branches renamed), the HISTORY map heading, each source restructured, each clashing term and how it was settled, and that the changes aren't committed. Done when the user has every item on that list.

### 8. Offer JUMPPOINT

Follow the offer protocol in `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` (§ Offer protocol): ask the user whether to update JUMPPOINT now (recommended yes: the merged JUMPPOINT is still the kept set's), and only on a yes run update-jumppoint in a subagent, with the two-step relay. Never write `docs/JUMPPOINT.md` yourself. On a no, say JUMPPOINT still shows the kept set's next step and `/update-jumppoint` refreshes it anytime.

Done when the user answered and, on a yes, the subagent's one line is shown.

## Rules

- **Ask before acting.** Nothing changes before step 2's questions are answered; the user has the final say on each check (D51).
- **Renumber only through the script.** Never edit IDs or phase numbers by hand; the script's HISTORY map is how an old ID is traced (R19.4).
- **Sources go last.** Only the script deletes them, after its HISTORY entry is confirmed (N6.3).
