---
name: gather-jumppoint
description: Start a fresh session from docs/JUMPPOINT.md - read it, then only the phase doc and IDs it links, and give a short brief (phase, frontier tasks, blocked tasks, open questions, the next command). Read-only. Use when the user runs /gather-jumppoint, opens a new window and asks where things stand, what's next, or to resume or pick up the project.
---

# Gather Jumppoint

Tell the user where the project stands and what to run next, having read as little as possible. This skill is read-only: it never writes, edits, moves or deletes a file, and never runs a command that does.

## Process

### 1. Read JUMPPOINT

Read `docs/JUMPPOINT.md` whole. If it's missing, stop and say so: suggest `update-jumppoint` (or `grill-requirements` if there's no `docs/REQUIREMENTS.md` either). Don't go looking through the other docs instead.

From its **Next** section take the phase number and name, its tag, the R-ids it closes, the phase doc link and the next action. From **Open questions** take the O-ids listed.

Done when you have the phase, its tag, its R-ids, the phase doc link (or the skill Next names instead) and the open O-ids, or you've stopped because the file is missing.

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

Reply in chat, short, in this order:

- **Phase:** `Phase NN: <Name>` with its tag and the R-ids it closes.
- **Frontier:** each task as `NN <title>` with the R-ids it covers and the requirement's few words from its row.
- **In flight / not verified:** each with its branch, if any.
- **Blocked:** each with its R-ids and what it waits for.
- **Open questions:** the blocking O-ids, or "none blocking".
- **Next command:** one exact command to run now, from JUMPPOINT's next action. Usually `/budhil-thijm-skills:implement-phase <NN>` when there are frontier tasks; the skill JUMPPOINT names when the phase has no phase doc or tasks yet.

If JUMPPOINT looks stale (a task status it mentions no longer matches the grep), say so in one line and suggest `update-jumppoint`. Don't fix it yourself.

Done when the brief has all six items, in this order, and you've written no file.
