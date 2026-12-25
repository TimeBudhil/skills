---
name: grill-requirements
description: Grill the user about a software project until its scope is pinned down, then write docs/REQUIREMENTS.md sorted into In-Scope, Stretch, Out-of-Scope and Non-functional requirements, plus docs/GLOSSARY.md and docs/HISTORY.md; records the merge mode and hands the project's flows to to-flows. Use when the user wants to gather, scope or define requirements for a new or existing project, or update an existing REQUIREMENTS.md.
---

# Grill Requirements

Interview the user relentlessly about their project, then write `docs/REQUIREMENTS.md`, `docs/GLOSSARY.md`, `docs/HISTORY.md` and `docs/flows/INDEX.md` (with its flow files through to-flows). The user is a developer scoping their own work: speak plainly, skip jargon explanations, and push hard on fuzzy answers.

## The docs you write

Each doc's format is defined in one shared template:

- `${CLAUDE_PLUGIN_ROOT}/templates/REQUIREMENTS.md`
- `${CLAUDE_PLUGIN_ROOT}/templates/GLOSSARY.md`
- `${CLAUDE_PLUGIN_ROOT}/templates/HISTORY.md`

The ID scheme, status tags, `docs/` layout and HISTORY entry shape are in `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md`. Read all four before step 1. Together they own each doc's headings, the four buckets, the ID levels, the acceptance-criterion rule, the status tags, the decision and open-question formats, the glossary's columns and the rules for appending to HISTORY. Follow them exactly and never restate them from memory: if they and this file ever disagree on a doc's shape, they win.

When the user gives a requirement, decide its level by the template's ID rules: if it bundles several behaviours, it's a capability, so break it down; if it's one behaviour, find or create its parent capability.

## Testable

Every row the template says needs an acceptance criterion gets one. When an answer is vague ("fast", "secure", "easy to use"), push back with a recommended concrete version and ask the user to confirm or adjust it.

## Recording decisions

Whenever the user picks between real alternatives that shape the build (stack, storage, architecture, a scope trade-off), that's a decision. Note it as the next free D-id as soon as it's made, with the alternatives you offered and the reason the user gave (or your recommendation's reason, if they just accepted it). If the reason isn't clear, ask for it in the next round. Every noted decision ends up as one line in the REQUIREMENTS template's decisions section, and its why and rejected alternatives as one line in a HISTORY entry.

## Recording terms

Keep a running list of the domain terms the interview uses: the nouns, roles, states and named parts that mean something specific in this project (the GLOSSARY template says what counts). When the user uses two words for one thing, ask which one to keep and note the other as one to avoid. Every term on the list ends up as a GLOSSARY row, and the REQUIREMENTS rows use the same words.

## Asking questions

Work in **rounds**. Each round asks every question you can ask now without guessing at answers you haven't heard yet; questions that depend on an open answer wait for a later round.

- **Multiple-choice questions** go through the `AskUserQuestion` tool, up to 4 per call. Put your recommended option first with "(Recommended)" at the end of its label. The tool adds "Other" for free-text answers automatically.
- **Open-ended questions** (describe the problem, who uses it) go as plain text, numbered, each with your recommended answer or an example of a good one.
- If `AskUserQuestion` isn't available, ask every question as numbered text with a recommended answer, worded so "yes" accepts it.

Facts are your job; decisions are the user's. Anything you can learn by reading the codebase, look up yourself; never ask the user for it.

**Free-text answers:** when the user answers a question with `/huh`, `/wait-what` or `?`, follow `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Free-text answers.

## Process

### 1. Check what exists

Read what's there before asking anything:

- **`docs/JUMPPOINT.md`**, if it exists: read it first and follow its read rules for the other docs.
- **`docs/REQUIREMENTS.md`** (or the path the user named), if it exists: read it whole. This is the one skill allowed to. You're **updating**.
- **`docs/GLOSSARY.md`**, if it exists: read it whole, and start your term list from it.
- **`docs/HISTORY.md`**, if it exists: never read it. Grep it for the highest number used with each prefix (`grep -oE '\*\*D[0-9]+' docs/HISTORY.md`), since retired and closed IDs may only be there.
- **The codebase**, if there is one: explore it: stack, existing features, data models, routes, tests, config. Map each existing feature to a capability (an existing R row where one fits) and give it a status tag from the conventions (built and checked by a passing test: `✅`; built with no check you can run: `🔵`; incomplete: `🟡`). With no codebase, every row starts `⬜`.

**First round.** Open with what you found, so the user can confirm or correct it: each existing feature with an AI-generated suggestion for its capability and tag ("I see login with email/password, built, with a passing test: `✅`. Keep it in scope as-is?"). In update mode, ask in the same round only about:

- **Gaps:** features in the code with no row, and template sections that are empty or missing.
- **Changes:** what the user wants added, moved between buckets, or dropped.
- **Untestable items:** rows with no acceptance criterion, or one too vague to pass or fail.

Then skip every later step the existing file already settles, and run the rest only for the gaps and changes.

**Rules for an update** (the conventions file has the full ID rules):

- An existing ID never changes its number, and its row stays where it is. Edit its text or tag in place only when the user asked or the code shows the tag is out of date.
- A new item takes the next free ID with its prefix: one above the highest in REQUIREMENTS *and* HISTORY.
- A move between buckets retires the old ID and adds the item under a new ID in the new bucket. The retired line names its replacement.
- A dropped item is retired, not deleted.
- Every retirement and replaced text goes into this session's HISTORY entry, with the old text.

Done when you know whether this is a fresh file or an update; every existing feature you found has an AI-generated suggestion for its capability and tag; and, in an update, you have the highest ID used for each prefix and the list of gaps, changes and untestable items to ask about.

### 2. Context

Ask about the problem being solved, who the users are, what success looks like, and hard constraints (deadline, budget, team size, required tech).

Done when you can write the template's summary section in your own words and the user agrees with it.

### 3. Committed capabilities

Pull out the In-Scope capabilities, then drill each one into specific requirements with acceptance criteria. Probe the edges of each capability: errors, empty states, permissions, who can do what.

Done when every capability has at least one specific requirement, and every specific requirement has an acceptance criterion.

### 4. Exclusions

Right after the committed capabilities, while the edges are fresh: offer the adjacent features a user might assume are included (admin panel, mobile app, payments, notifications, import/export) and ask which are out. Record a reason for each.

Done when each adjacent feature you raised has been placed in a bucket.

### 5. Extras

Ask what they'd add with extra time. Also offer anything they hesitated on during step 3. These become Stretch items.

Done when the user has nothing more to add.

### 6. Quality bars

Read [nfr-checklist.md](nfr-checklist.md). Walk its areas, skipping any that clearly don't apply to this project (say which you skipped and why, in one line). Every kept area ends with testable Non-functional requirements.

Done when every checklist area is either covered by a requirement or skipped with a reason.

### 7. Merge mode

How a finished phase reaches main is one D-id per project (D24), in the wording of `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Dev flow (D49). First grep for it: `grep -nE '^- \*\*D[0-9]+:\*\* Merge mode: (by hand|push \+ PR|push \+ watch CI \+ merge)' docs/REQUIREMENTS.md` (decision lines only, the same pattern as implement-phase's script reads). If the project already has a merge-mode decision, skip this step and don't ask: changing it is amend's job. Otherwise ask one question (with `AskUserQuestion` if it's available): "When a phase is finished, how does it reach main?" with the options `by hand` (Recommended), `push + PR` and `push + watch CI + merge`; what each does is `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Dev flow's, so point there instead of explaining it. Record the answer as the next free D-id, exactly `- **D<n>:** Merge mode: <mode>` with nothing after the mode; its why goes in the HISTORY entry like any decision. One merge-mode D-id per project, never a second.

Done when REQUIREMENTS will hold exactly one merge-mode decision: the one that was there, or the one you just noted.

### 8. Flows

Ask the designated flow questions, as plain numbered text in one round, each with a recommended answer drawn from the capabilities so far. A flow is a path through the system worth naming: a user's main path, or a dev flow only where the project's differs from CONVENTIONS § Dev flow.

1. **Which flows?** Name each flow the project has, with its kind (`user`, `dev` or another one-word kind), or say "none".
2. **Trigger:** for each flow, what starts it, in one line.
3. **Steps:** for each flow, its steps in order, one action each. You map each step to the R or D ids it relies on; ask only where no row fits (that's a gap for step 3's capabilities, not an invented id).
4. **End state:** for each flow, what's true when it ends, in one line.

In an update, read `docs/flows/INDEX.md` whole if it exists (never a flow file) and ask also which listed flows change, by F-id. "None" is a full answer: ask nothing more about flows.

Done when every named flow has a kind, trigger, steps mapped to ids and end state, or the user said there are none.

### 9. Write and review

Create `docs/` if it's missing, then write `docs/REQUIREMENTS.md` (unless the user named another path) from the template's skeleton. In an update, edit the existing file in place instead, keeping every existing row and line, and update its `_Last updated_` date. See [example.md](example.md) for the level of detail to match. Every decision you noted becomes a D-id line. Anything still unresolved becomes an O-id, not a silent assumption.

Show the user a short summary (capability counts per bucket, the decisions, and the open questions) and ask one final round: anything to move, add, or cut? Apply changes.

Then write the other two docs:

- **GLOSSARY:** write `docs/GLOSSARY.md` from its template's skeleton with every term on your list. If it exists, add the new terms and fix changed meanings in place, as its template says.
- **HISTORY:** if `docs/HISTORY.md` doesn't exist, write it from its template's skeleton with one entry for this session. If it exists, append the entry the way its template says, without reading the file. The entry has one line per D-id you recorded (the why and the rejected alternatives), and one line per ID you retired or replaced, with its old text.

Done when the user confirms the files; REQUIREMENTS' `##` headings are exactly its template's, in the template's order; every R and N row carries exactly one status tag; every R and N child has an acceptance criterion; GLOSSARY holds every term on your list; and every D-id you recorded greps to exactly one line in HISTORY.

### 10. Write flows

Flows are written after REQUIREMENTS, so every id a step cites exists. If `docs/flows/INDEX.md` doesn't exist (check with `test -f`, don't read it), write it from `${CLAUDE_PLUGIN_ROOT}/templates/FLOWS-INDEX.md`'s skeleton with `_None._` as the whole `## Flows` section (R21.2). With no flows named in step 8, that's all: a project with no flows still has `docs/flows/INDEX.md` saying `_None._`.

With flows named, run to-flows the way `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Offer protocol runs update-jumppoint, without the question (the user already answered the flow questions): start one subagent (the Agent tool) for all the flows, on the model § Agent models gives `to-flows`, with this brief, followed by one entry per flow in the brief format `${CLAUDE_PLUGIN_ROOT}/skills/to-flows/SKILL.md` § Two ways in gives (read that section for it):

> Run the to-flows skill on this project's docs/ from this brief, asking nothing, and reply with exactly one line: `flows: F<n> <file>, ...` (then `; not written: <names>` if any), or the error.

Show the user that line as is. Never read the flow files or INDEX.md afterwards to check them; the subagent ran to-flows' own check. A flow named under "not written" goes back to the user as a gap.

Done when INDEX.md exists and, with flows named, the subagent's one line has been shown.

### 11. Offer JUMPPOINT

Follow the offer protocol in `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` (§ Offer protocol): ask the user whether to update JUMPPOINT now, and only on a yes run update-jumppoint in a subagent. Never write `docs/JUMPPOINT.md` yourself. Done when the user answered and, on a yes, update-jumppoint has run.
