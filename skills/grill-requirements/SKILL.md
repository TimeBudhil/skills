---
name: grill-requirements
description: Grill the user about a software project until its scope is pinned down, then write docs/REQUIREMENTS.md sorted into In-Scope, Stretch, Out-of-Scope and Non-functional requirements. Use when the user wants to gather, scope or define requirements for a new or existing project, or update an existing REQUIREMENTS.md.
---

# Grill Requirements

Interview the user relentlessly about their project, then write `docs/REQUIREMENTS.md`. The user is a developer scoping their own work: speak plainly, skip jargon explanations, and push hard on fuzzy answers.

## The doc you write

The format of REQUIREMENTS.md is defined in one shared template: `${CLAUDE_PLUGIN_ROOT}/templates/REQUIREMENTS.md`. The ID scheme, status tags, `docs/` layout and HISTORY entry shape are in `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md`. Read both before step 1. Together they own the doc's headings, the four buckets, the ID levels, the acceptance-criterion rule, the status tags and the decision and open-question formats. Follow them exactly and never restate them from memory: if they and this file ever disagree on the doc's shape, they win.

When the user gives a requirement, decide its level by the template's ID rules: if it bundles several behaviours, it's a capability, so break it down; if it's one behaviour, find or create its parent capability.

## Testable

Every row the template says needs an acceptance criterion gets one. When an answer is vague ("fast", "secure", "easy to use"), push back with a recommended concrete version and ask the user to confirm or adjust it.

## Recording decisions

Whenever the user picks between real alternatives that shape the build (stack, storage, architecture, a scope trade-off), that's a decision. Note it as the next free D-id as soon as it's made, with the alternatives you offered and the reason the user gave (or your recommendation's reason, if they just accepted it). If the reason isn't clear, ask for it in the next round. Every noted decision ends up as one line in the template's decisions section.

## Asking questions

Work in **rounds**. Each round asks every question you can ask now without guessing at answers you haven't heard yet; questions that depend on an open answer wait for a later round.

- **Multiple-choice questions** go through the `AskUserQuestion` tool, up to 4 per call. Put your recommended option first with "(Recommended)" at the end of its label. The tool adds "Other" for free-text answers automatically.
- **Open-ended questions** (describe the problem, who uses it) go as plain text, numbered, each with your recommended answer or an example of a good one.
- If `AskUserQuestion` isn't available, ask every question as numbered text with a recommended answer, worded so "yes" accepts it.

Facts are your job; decisions are the user's. Anything you can learn by reading the codebase, look up yourself; never ask the user for it.

## Process

### 1. Check what exists

- If `docs/REQUIREMENTS.md` exists (or the user named a path), read it. You're **updating**: keep IDs stable, fill gaps, move items between buckets on request, and add new items with the next free ID. Skip steps the existing file already settles, and ask only about gaps and changes.
- If there's a codebase, explore it: stack, existing features, data models, routes, tests, config. Map each existing feature to a capability and give it a status tag from the conventions (built and checked by a passing test: `✅`; built with no check you can run: `🔵`; incomplete: `🟡`). With no codebase, every row starts `⬜`. Present what you inferred in the first round so the user can confirm or correct it ("I see login with email/password. Keep it in scope as-is?").

Done when you know whether this is a fresh file or an update, and every existing feature you found has a proposed capability and tag.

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

### 7. Write and review

Create `docs/` if it's missing, then write `docs/REQUIREMENTS.md` (unless the user named another path) from the template's skeleton. See [example.md](example.md) for the level of detail to match. Every decision you noted becomes a D-id line. Anything still unresolved becomes an O-id, not a silent assumption.

Show the user a short summary (capability counts per bucket, the decisions, and the open questions) and ask one final round: anything to move, add, or cut? Apply changes.

Done when the user confirms the file; its `##` headings are exactly the template's, in the template's order; every R and N row carries exactly one status tag; and every R and N child has an acceptance criterion.
