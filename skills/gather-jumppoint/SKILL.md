---
name: gather-jumppoint
description: Start a fresh session from docs/JUMPPOINT.md - read it, then only the phase doc and IDs it links, and give a short brief (phase, frontier tasks, blocked tasks, open questions, the next steps with their commands). Takes an optional branch and reads from it without checking it out. Read-only. Use when the user runs /gather-jumppoint, opens a new window and asks where things stand, what's next, or to resume or pick up the project.
---

# Gather Jumppoint

Tell the user where the project stands and what to run next, having read as little as possible. This skill is read-only: it never writes, edits, moves or deletes a file, and never runs a command that does.

## Process

### 0. A named branch

Only when the user gave a branch (`/gather-jumppoint <branch>`); otherwise read the working copy and skip this step. From the project root:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/gather-jumppoint/scripts/branch_ref.py" <branch>
```

It prints the `<ref>` to read, marked `(last fetched copy)` when the branch is only on a remote. Exit 3 (unknown branch, or no JUMPPOINT on it): show the user its line, which names the branch, and stop. Don't fall back to the working copy. If the script can't run, say why and stop; don't look the branch up another way.

With a `<ref>`, every doc in steps 1 and 2 is read from it through git, never from the working copy, and the same limits apply:

- a whole file: `git show <ref>:./docs/JUMPPOINT.md` (then the linked `phase.md`; if git says it doesn't exist there, there's no phase doc);
- task status: `git grep -E '^\*\*(Status|Blocked by|Covers):\*\*' <ref> -- 'docs/phases/<NN-slug>/tasks/*.md'`;
- R rows and O-ids: `git grep -h -E '^\| (R4\.1|…) \|' <ref> -- docs/REQUIREMENTS.md`.

Never check out, switch to or fetch a branch: the user's checkout and refs stay as they are.

Done when you have the `<ref>`, or you've stopped on exit 3.

### 1. Read JUMPPOINT

Read `docs/JUMPPOINT.md` whole. If it's missing, stop and say so: suggest `update-jumppoint` (or `grill-requirements` if there's no `docs/REQUIREMENTS.md` either). Don't go looking through the other docs instead.

From its **Next** section take the phase number and name, its tag, the R-ids it closes, the phase doc link, the main step (**Next action**) and every line under **Alternatives** (labelled `Alternatives (AI-generated suggestions)`, or `Alternatives` in a file written earlier), each with its command. A JUMPPOINT in the old form has one next action and no Alternatives: brief that one, and don't invent others. From **Open questions** take the O-ids listed.

Done when you have the phase, its tag, its R-ids, the phase doc link (or the skill Next names instead), the next steps and the open O-ids, or you've stopped because the file is missing.

### 2. Read only what it links

- **Phase doc:** read the `phase.md` that Next links, if it exists. If Next names a skill to run instead (no phase doc yet), skip to step 3.
- **Task status:** grep the phase's task files for their status, blockers and covers, in one call:
  `grep -H -E '^\*\*(Status|Blocked by|Covers):\*\*' docs/phases/<NN-slug>/tasks/*.md`
  Don't read task files whole.
- **R rows:** for the R-ids those tasks cover, grep their rows in REQUIREMENTS, one call for all of them: `grep -E '^\| (R4\.1|R4\.2|…) \|' docs/REQUIREMENTS.md`. Never read REQUIREMENTS whole.
- **Open questions:** if JUMPPOINT lists O-ids, grep each one's line in REQUIREMENTS.

Don't open PLAN, HISTORY, GLOSSARY, other phases' folders or code. JUMPPOINT has already chosen the phase; trust it.

Done when you know, for every task in the phase, its status, its blockers and the R-ids it covers.

### 3. Sort the tasks

- **Frontier:** `⬜` tasks whose Blocked by tasks are all `✅` (or `None`).
- **In flight:** `🟡` tasks, with the branch on their claim.
- **Built, not verified:** `🔵` tasks, with their branch.
- **Blocked:** `⬜` tasks waiting on a task that isn't `✅`; name what each waits for.
- **Done:** `✅` tasks, as a count only.

Done when every task of the phase is in exactly one of these groups.

### 4. Brief the user

Reply in chat, short, in this order. When you read from a branch, start with one line above the list: `From branch <branch> (last fetched copy, if so): the commands below need that branch merged or checked out first.`

- **Phase:** `Phase NN: <Name>` with its tag and the R-ids it closes.
- **Frontier:** each task as `NN <title>` with the R-ids it covers and the requirement's few words from its row.
- **In flight / not verified:** each with its branch, if any.
- **Blocked:** each with its R-ids and what it waits for.
- **Open questions:** the blocking O-ids, or "none blocking".
- **Next steps:** the main step first, then every alternative under the heading `AI-generated suggestions`, each with its command exactly as JUMPPOINT writes it, numbered so the user can pick. Don't run any. In the old form, the one next action with its command; if it names none, give one: usually `/budhilthijm-skills:implement-phase <NN>` when there are frontier tasks, else the skill it names.

If JUMPPOINT looks stale (a task status it mentions no longer matches the grep), say so in one line and suggest `update-jumppoint`. Don't fix it yourself.

Done when the brief has all six items, in this order, and you've written no file.
