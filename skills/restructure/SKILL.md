---
name: restructure
description: Move a project's existing docs (notes, specs, roadmaps, reports, a CONTEXT file) into the pack's standard docs/ set, archiving whatever fits nowhere to HISTORY so nothing is lost. Use when a project that predates the pack wants to adopt it, or the user wants to migrate, restructure or standardize its docs.
---

# Restructure

Move a project's existing docs into the standard set: `docs/REQUIREMENTS.md`, `docs/GLOSSARY.md`, `docs/HISTORY.md` and, when the sources hold a roadmap, `docs/PLAN.md`. You inventory the sources, propose where each section goes, the user approves, then you write the docs, archive every section that fits nowhere to HISTORY and remove the moved files.

It moves docs only. It never changes code, and never edits README or CLAUDE.md files. It moves content without rewriting it beyond fitting the templates; grill-requirements makes it consistent afterwards.

## The docs you write

- **Formats:** `${CLAUDE_PLUGIN_ROOT}/templates/REQUIREMENTS.md`, `${CLAUDE_PLUGIN_ROOT}/templates/GLOSSARY.md`, `${CLAUDE_PLUGIN_ROOT}/templates/HISTORY.md` and `${CLAUDE_PLUGIN_ROOT}/templates/PLAN.md`. Each owns its doc's headings, fields and budget.
- **IDs, status tags, `docs/` layout, HISTORY entry shape:** `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md`.

Read all five before step 1, and follow them exactly. If they and this file ever disagree on a doc's shape, they win.

## Sources and sections

A **source** is a Markdown file in the project that isn't a README, CLAUDE.md, AGENTS.md, LICENSE, CHANGELOG or CONTRIBUTING file and isn't under a dot folder or a dependency or build folder. A **section** is one `##` heading with everything under it; the text before a file's first `##` (other than its `#` title) is the section `(intro)`. The inventory script lists them:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/restructure/scripts/inventory.py" .
```

It prints one line per section, `<path>:<line> § <heading>`. That list is what the mapping must cover: every line in it ends up placed or archived, exactly once.

## Process

### 1. Check what exists

- **`docs/JUMPPOINT.md`**, if it exists: read it first and follow its read rules.
- **Inventory:** run the script above from the project root. Read each source it lists whole; they're your input.
- **Existing standard docs:** a source at a standard path (say a `docs/PLAN.md` not in the template's shape) is rewritten in place. If `docs/HISTORY.md` already exists, never open it: grep it for the highest number used with each prefix (`grep -oE '\*\*[RNSXDO][0-9]+' docs/HISTORY.md`), so new IDs don't reuse one.
- **Safety:** run `git status --porcelain`. If the project isn't a git repo, or a source has uncommitted changes, say so and ask before going on: step 5 removes the sources, and git is how they're recovered.

Done when you have the section list, have read every source, and know the next free ID for each prefix.

### 2. Propose the mapping

For every section in the list, pick one target:

- **REQUIREMENTS:** problem, users, goals and constraints → § Summary; features and must-haves → In-Scope rows; nice-to-haves → Stretch; non-goals → Out-of-Scope; quality bars (speed, security, limits) → Non-functional; decisions → Decisions; open questions → Open Questions.
- **GLOSSARY:** definitions of the project's own terms.
- **PLAN:** roadmap milestones or phases of work still to do, each as a phase closing the R-ids made from the same content.
- **HISTORY (archived):** everything else: finished work, meeting notes, reports, past discussions, anything that fits no template section.

A section whose content belongs in two docs names both targets. When unsure, archive: an archived section loses nothing, a forced placement distorts the template.

Show the mapping as a table, one row per section in the script's order: source path, heading, target doc and section (or HISTORY). Under it, say which files step 5 will remove. Ask the user to approve or correct it (use `AskUserQuestion` with "Approve (Recommended)" first if it's available). Apply their changes and show the table again until they approve. Write nothing before approval.

Done when the user has approved a mapping that covers every section in the list.

### 3. Write the standard set

Create `docs/` if it's missing. Write `docs/REQUIREMENTS.md`, `docs/GLOSSARY.md` and, if the mapping placed anything there, `docs/PLAN.md`, each from its template's skeleton:

- **Project name:** the README's title, else the folder name.
- **Content:** only what the placed sections say, in their own words, cut to fit the template's rows and lines. Don't invent requirements, criteria, phases or terms. A template section nothing was placed in says what its template says for empty.
- **IDs:** numbered from the next free ID with each prefix (from 1 on a new project), per the conventions.
- **Status tags:** every R and N row gets one: the state the source gives (done and checked `✅`, done `🔵`, partly done `🟡`), else `` `⬜` ``. grill-requirements checks them against the code afterwards.
- **Acceptance criteria:** the source's own, if it gives one (a number or limit it states, like "under 200 ms", is one: put it in the criterion column, not only in the requirement); else `_None stated._`, which grill-requirements' untestable-items round picks up.
- **PLAN:** one phase per placed milestone, in the source's order, with the template's fields. Don't add phases to cover R-ids no milestone mentions; to-plan does that later.
- **JUMPPOINT:** never written here (step 7).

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

A section with two targets lists both after the arrow, separated by `; `. If `docs/HISTORY.md` doesn't exist, write it from its template's skeleton with this as its first entry. If it exists, append the entry with a shell append, without reading the file.

Done when `grep -c '^- \*\*\(Placed\|Archived\):\*\*' docs/HISTORY.md` counts at least one line per section (more if the file had earlier restructure entries) and every archived section's text is quoted under its line.

### 5. Remove the moved sources

Remove every source whose sections are all in the entry: `git rm` for tracked files, `rm` otherwise, then any folder left empty. A source at a standard path was rewritten in step 3; leave it. Never remove or edit anything else.

Done when the inventory script lists no source outside the standard set.

### 6. Check

- **Covered:** every section from step 1's list is on exactly one Placed or Archived line in the new entry.
- **Layout:** `docs/` holds only standard docs and `phases/` folders; REQUIREMENTS, GLOSSARY and HISTORY exist; each doc's `##` headings are its template's.
- **Docs only:** `git status --porcelain` shows changes only under `docs/` and at the removed sources' paths. If anything else changed, put it back.

Show the user the counts (sections placed, sections archived, IDs made, files removed). Done when all three checks pass.

### 7. Offer JUMPPOINT

Follow the offer protocol in `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` (§ Offer protocol): ask the user whether to update JUMPPOINT now, and only on a yes run update-jumppoint in a subagent. Never write `docs/JUMPPOINT.md` yourself.
