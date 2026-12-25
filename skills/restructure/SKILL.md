---
name: restructure
description: Move a project's existing docs (notes, specs, roadmaps, reports, a CONTEXT file) into the pack's standard docs/ set, archiving whatever fits nowhere to HISTORY so nothing is lost. Use when a project that predates the pack wants to adopt it, or the user wants to migrate, restructure or standardize its docs.
---

# Restructure

Move a project's existing docs into the standard set: `docs/REQUIREMENTS.md`, `docs/GLOSSARY.md`, `docs/HISTORY.md`, `docs/flows/INDEX.md` and, when the sources hold a roadmap or an active spec, `docs/PLAN.md` and its phase folders. You inventory the sources, propose where each section goes, the user approves, then you write the docs, archive every section that fits nowhere to HISTORY and remove the moved files. Every run ends the same way: the JUMPPOINT line in CLAUDE.md (only offered on a re-run), the grill-requirements follow-up, the JUMPPOINT offer. A run by merge-docs is the one exception (§ Run by merge-docs).

It moves docs only. It never changes code and never edits a README; its one change to CLAUDE.md is the JUMPPOINT line (step 7). It moves content without rewriting it beyond fitting the templates; grill-requirements makes it consistent afterwards.

## The docs you write

- **Formats:** `${CLAUDE_PLUGIN_ROOT}/templates/REQUIREMENTS.md`, `${CLAUDE_PLUGIN_ROOT}/templates/GLOSSARY.md`, `${CLAUDE_PLUGIN_ROOT}/templates/HISTORY.md`, `${CLAUDE_PLUGIN_ROOT}/templates/PLAN.md` and, for active specs, `${CLAUDE_PLUGIN_ROOT}/templates/PHASE.md`. Each owns its doc's headings, fields and budget.
- **IDs, status tags, `docs/` layout, HISTORY entry shape:** `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md`.

Read them all before step 1, and follow them exactly. If they and this file ever disagree on a doc's shape, they win.

## Sources and sections

A **source** is a Markdown file in the project that isn't a README, CLAUDE.md, AGENTS.md, LICENSE, CHANGELOG or CONTRIBUTING file and isn't under a dot folder or a dependency or build folder. A **section** is one `##` heading with everything under it; the text before a file's first `##` (other than its `#` title) is the section `(intro)`. The inventory script lists them:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/restructure/scripts/inventory.py" .
```

It prints one line per section, `<path>:<line> § <heading>`. That list is what the mapping must cover: every line in it ends up placed or archived, exactly once.

**Free-text answers:** when the user answers a question with `/huh`, `/wait-what` or `?`, follow `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Free-text answers.

## Run by merge-docs

When merge-docs runs this skill on a doc set it's about to merge, it says so in its call. Run steps 1 to 6 as usual, through Check, then stop and report to merge-docs: skip Add the CLAUDE.md line, Follow up with grill-requirements and Offer JUMPPOINT. merge-docs makes the one JUMPPOINT offer for the merged set, and the CLAUDE.md line and the grill-requirements follow-up belong to the merged project, not to one source.

## Process

### 1. Check what exists

- **Re-run:** run `python3 "${CLAUDE_PLUGIN_ROOT}/skills/restructure/scripts/inventory.py" --layout .` from the project root. If it prints `standard`, the project is already in the standard set: say so, write nothing in `docs/`, and go straight to step 7 (offer the CLAUDE.md line, then the follow-up and the offer). Otherwise it names what's missing or outside the set; carry on.
- **`docs/JUMPPOINT.md`**, if it exists: read it first and follow its read rules.
- **Inventory:** run the script above from the project root. Read each source it lists whole; they're your input.
- **Existing standard docs:** a source at a standard path (say a `docs/PLAN.md` not in the template's shape) is rewritten in place. If `docs/HISTORY.md` already exists, never open it: grep it for the highest number used with each prefix (`grep -oE '\*\*[RNSXDO][0-9]+' docs/HISTORY.md`), so new IDs don't reuse one.
- **Safety:** run `git status --porcelain --ignored`. If the project isn't a git repo, or a source has uncommitted changes, is untracked (`??`) or is ignored (`!!`, or under an ignored folder), say so, naming those sources, and ask before going on: step 5 removes the sources, and git is how they're recovered, so an untracked or ignored source survives only in HISTORY or its target doc.

Done when you have the section list, have read every source, and know the next free ID for each prefix.

### 2. Propose the mapping

For every section in the list, pick one target:

- **REQUIREMENTS:** problem, users, goals and constraints → § Summary; features and must-haves → In-Scope rows; nice-to-haves → Stretch; non-goals → Out-of-Scope; quality bars (speed, security, limits) → Non-functional; decisions → Decisions; open questions → Open Questions.
- **GLOSSARY:** definitions of the project's own terms.
- **PLAN:** roadmap milestones or phases of work still to do, each as a phase closing the R-ids made from the same content.
- **HISTORY (archived):** everything else: finished work, meeting notes, reports, past discussions, anything that fits no template section.

Some sources have a known shape:

- **A decisions table** (a section whose heading says decisions, holding a table): each row becomes one D-id line in REQUIREMENTS § Decisions, and its reasoning (why, alternatives, date) goes to HISTORY, never REQUIREMENTS. Target: REQUIREMENTS.md § Decisions; HISTORY.md § this entry.
- **A glossary** (in a CONTEXT-style doc or anywhere else): every term becomes a GLOSSARY row. The rest of that doc is placed or archived section by section like any other source; no CONTEXT doc survives: GLOSSARY holds its terms.
- **Specs** (one file per feature or change): an **active spec** (in progress or not started) becomes a phase: its sections go to `phases/NN-slug/phase.md`, with its behaviours as R rows and a PLAN row for the phase. A **done spec** (its status says done, shipped or complete, or every checkbox is ticked) is archived whole. When a spec's status isn't clear, ask.
- **Existing IDs:** an ID that fits the conventions' scheme (right prefix for what it is, a plain number, not already used for something else) keeps its number. Any other (`D2b`, `ADR-3`, `REQ-07`, a bare `3`) gets the next free ID with its prefix, recorded in step 4's ID map so old commits stay traceable.

A section whose content belongs in two docs names both targets. When unsure, archive: an archived section loses nothing, a forced placement distorts the template.

Show the mapping under the line `AI-generated suggestion:`, as a table, one row per section in the script's order: source path, heading, target doc and section (or HISTORY). Under it, list the IDs to be renumbered (old → new), say which files step 5 will remove, marking each untracked or ignored one ("not in git: survives only in HISTORY or its target"), and that step 7 adds one line to CLAUDE.md. Ask the user to approve or correct it (use `AskUserQuestion` with "Approve (Recommended)" first if it's available). Apply their changes and show the table again until they approve. Write nothing before approval.

Done when the user has approved a mapping that covers every section in the list.

### 3. Write the standard set

Create `docs/` if it's missing. Write `docs/REQUIREMENTS.md`, `docs/GLOSSARY.md` and, if the mapping placed anything there, `docs/PLAN.md`, each from its template's skeleton:

- **Project name:** the README's title, else the folder name.
- **Content:** only what the placed sections say, in their own words, cut to fit the template's rows and lines. Don't invent requirements, criteria, phases or terms. A template section nothing was placed in says what its template says for empty.
- **IDs:** an existing ID that fits the scheme stays as it is; every other item is numbered from the next free ID with its prefix (one above the highest kept or used, from 1 on a new project), per the conventions.
- **Decisions:** one line per decision in REQUIREMENTS, the decision alone, in the template's decision format; its why and rejected alternatives go to HISTORY in step 4, never in REQUIREMENTS.
- **GLOSSARY:** one row per source term, its meaning in the source's words, sorted as the template says.
- **Status tags:** every R and N row gets one: the state the source gives (done and checked `✅`, done `🔵`, partly done `🟡`), else `` `⬜` ``. grill-requirements checks them against the code afterwards.
- **Acceptance criteria:** the source's own, if it gives one (a number or limit it states, like "under 200 ms", is one: put it in the criterion column, not only in the requirement); else `_None stated._`, which grill-requirements' untestable-items round picks up.
- **PLAN:** one phase per placed milestone or active spec, in the source's order, with the template's fields. Don't add phases to cover R-ids no milestone mentions; to-plan does that later.
- **Phase folders:** each active spec's phase gets `docs/phases/NN-slug/phase.md` from the PHASE template, its number and name matching its PLAN row, holding only what the spec says (a section with nothing placed in it says what the template says for empty). Tasks are left to to-tasks.
- **Flows index:** if `docs/flows/INDEX.md` is missing (check with `test -f`, never read an existing one), write it from `${CLAUDE_PLUGIN_ROOT}/templates/FLOWS-INDEX.md`'s skeleton with `_None._` as the whole `## Flows` section (R21.2, D36). The first skill to write a project's docs set writes it, so a project with no flows still has it. Flow files already under `docs/flows/` stay as they are.
- **JUMPPOINT:** never written here (step 9).

Done when every placed section's content is in its target doc and each doc's `##` headings are its template's, in its order.

### 4. Archive and record the mapping

Write one HISTORY entry for the run, in the conventions' entry shape, headed:

```markdown
## YYYY-MM-DD: Restructured existing docs into the standard set (<IDs made, or "no IDs">)
```

Under it, one line per section, in the script's order, in exactly one of these two forms. An archived section's text follows its line in full, every line quoted with `  > ` (a blank line as `  >`), so its headings can't break HISTORY's own:

```markdown
- **Placed:** `<path>` § <heading> → <DOC>.md § <where>
- **Archived:** `<path>` § <heading> → HISTORY.md, text below
  > <the section's text, line for line, without its heading>
```

A section with two targets lists both after the arrow, separated by `; `. A target is its path under `docs/`, without the `docs/` prefix (`REQUIREMENTS.md § In-Scope`, `phases/01-search/phase.md § Solution`).

After the mapping lines, in the same entry: one line per D-id made from a decisions table, in the D-id line shape of `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § HISTORY entries, with the source's own why and alternatives (its words, not a rewrite; `Rejected: none stated.` when it gives none), then one line per renumbered ID:

```markdown
- **ID map:** `<old ID>` → <new ID>
```

IDs kept as they are get no ID map line. If `docs/HISTORY.md` doesn't exist, write it from its template's skeleton with this as its first entry. If it exists, append the entry with a shell append, without reading the file.

Done when `grep -c '^- \*\*\(Placed\|Archived\):\*\*' docs/HISTORY.md` counts at least one line per section (more if the file had earlier restructure entries) and every archived section's text is quoted under its line.

### 5. Remove the moved sources

Remove every source whose sections are all in the entry: `git rm` for tracked files, `rm` otherwise, then any folder left empty. A source at a standard path was rewritten in step 3; leave it. Never remove or edit anything else.

Done when `inventory.py --layout .` prints no `outside:` line.

### 6. Check

- **Covered:** every section from step 1's list is on exactly one Placed or Archived line in the new entry.
- **Decisions and terms:** every decisions-table row is a D-id line in REQUIREMENTS with its why line in the entry (and an ID map line if it was renumbered); every source glossary term is a GLOSSARY row.
- **Layout:** `docs/` holds only standard docs and `phases/` folders; REQUIREMENTS, GLOSSARY, HISTORY and `flows/INDEX.md` exist; each doc's `##` headings are its template's.
- **Docs only:** `git status --porcelain` shows changes only under `docs/` and at the removed sources' paths. If anything else changed, put it back.

Show the user the counts (sections placed, sections archived, IDs made, IDs renumbered, files removed). Done when all four checks pass.

### 7. Add the CLAUDE.md line

On a re-run (step 1 found the standard set), offer the line instead of adding it: if `grep -c 'docs/JUMPPOINT.md' CLAUDE.md` already prints 1, say it's already there and go on; otherwise ask the user whether to add it, and run the script below only on a yes. On a first run, just run it, from the project root:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/restructure/scripts/jumppoint_line.py" .
```

It adds one line telling sessions to read `docs/JUMPPOINT.md` first, right under CLAUDE.md's title, and creates CLAUDE.md if there is none. If a line already mentions `docs/JUMPPOINT.md` it changes nothing, so a re-run never duplicates it. Tell the user what it printed (`added`, `created` or `already there`). Never edit CLAUDE.md any other way.

Done when `grep -c 'docs/JUMPPOINT.md' CLAUDE.md` prints 1, or on a re-run the user declined the line.

### 8. Follow up with grill-requirements

Ask this on every run, first run or re-run: "Run grill-requirements now, in gap-fill or full mode?" (with `AskUserQuestion` if it's available: "Gap-fill (Recommended)" first, then "Full"; else as text naming both modes). Never skip the question, even when the user said earlier which mode they want: ask it here, after the CLAUDE.md line, in its own words naming both modes, and only then take the answer (an earlier one included).

- **Gap-fill:** grill-requirements' update mode as it stands: it asks only about gaps, changes and untestable items in the migrated docs.
- **Full:** every step of the interview, even those the migrated docs seem to settle, to confirm each row with the user.

Then run the `grill-requirements` skill (the Skill tool), telling it which mode the user chose. If the user declines both, stop here and say `/grill-requirements` runs it anytime.

Done when the question was asked and the chosen mode was started (or declined).

### 9. Offer JUMPPOINT

If grill-requirements ran in step 8, it ended with this offer itself; don't ask twice. Otherwise follow the offer protocol in `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` (§ Offer protocol): ask the user whether to update JUMPPOINT now, and only on a yes run update-jumppoint in a subagent. Never write `docs/JUMPPOINT.md` yourself.

Done when the offer was made (here or by grill-requirements in step 8) and, on a yes, update-jumppoint has run.
