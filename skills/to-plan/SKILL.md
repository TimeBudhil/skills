---
name: to-plan
description: Group a project's requirement IDs into ordered phases with dependencies and write docs/PLAN.md. Use after grill-requirements, when the user wants to plan, phase, sequence or order the work, or re-plan after REQUIREMENTS.md changed.
---

# To Plan

Turn `docs/REQUIREMENTS.md` into `docs/PLAN.md`: an ordered list of phases, each closing a set of R-ids. You suggest the phases, the user approves them, then you write the file. On a re-run, phases already started or done never change.

## The doc you write

- **Format:** `${CLAUDE_PLUGIN_ROOT}/templates/PLAN.md`. It owns PLAN's headings, the Phases table columns, the four `- **Label:**` fields of a phase section, the budget, the no-task-text rule and the one-line rule for done phases.
- **IDs, status tags, roll-up, `docs/` layout:** `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md`.

Read both before step 1, and follow them exactly. If they and this file ever disagree on PLAN's shape, they win.

## Reading REQUIREMENTS

Never read `docs/REQUIREMENTS.md` whole (N1.3). Planning needs only IDs, titles, decisions and open questions, so get them with these commands and nothing else:

```bash
# bucket and capability headings: R/N capability IDs, titles and tags
grep -nE '^#{2,3} ' docs/REQUIREMENTS.md
# child rows: ID and requirement text, without the acceptance criterion
grep -oE '^\| [RN][0-9]+\.[0-9]+ \| [^|]*' docs/REQUIREMENTS.md
# Stretch items (one line each)
grep -E '^- \*\*S[0-9]+' docs/REQUIREMENTS.md
# Decisions and Open Questions sections, and nothing after them
awk '/^## (Decisions|Open Questions)$/{p=1;print;next} /^## /{p=0} p' docs/REQUIREMENTS.md
```

If one specific child's meaning is unclear for ordering, grep that one ID (`grep -n 'R4.3' docs/REQUIREMENTS.md`). An R heading or row whose text is `_Retired …_` isn't planned.

**Free-text answers:** when the user answers a question with `/huh`, `/wait-what` or `?`, follow `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § Free-text answers.

## Process

### 1. Check what exists

- **`docs/JUMPPOINT.md`**, if it exists: read it first and follow its read rules.
- **`docs/REQUIREMENTS.md`:** read as above. If it's missing, stop and tell the user to run grill-requirements first.
- **`docs/PLAN.md`**, if it exists: read it whole. You're **re-planning** (see below).
- **Phase folders:** `ls docs/phases/` and each phase's task status lines (`grep -H '\*\*Status:\*\*' docs/phases/*/tasks/*.md`). Don't read task files further.

Done when you have the list of In-Scope capabilities (with children), the N-ids, the D-ids that constrain order, the open O-ids, and, on a re-run, which phases are frozen.

### 2. Propose phases

First, before grouping any R-ids, ask the user one question: "one phase or several?" (D31; with `AskUserQuestion` if it's available, "Several" first). Ask it on every run, re-runs included.

- On **one**, every In-Scope R-id goes into a single new phase (on a re-run, every In-Scope R-id not in a frozen phase; frozen phases stay as they are). Every N-id goes in it too, it's blocked by `none` (or by the frozen phases it needs), and its **Done when** is the project's end-to-end check. Skip the cutting rules below and propose that one phase.
- On **several**, cut the phases by the rules below.

Cut the In-Scope R-ids into phases:

- **Unit:** a phase closes whole capabilities (`R4`). Split a capability across phases only by its children (`R4.1, R4.2` here, `R4.3` later), never list a capability and its children both.
- **Every In-Scope R-id with work to do in exactly one phase** (R4.1). Nothing from Stretch or Out-of-Scope. Two kinds need no phase of their own: a built (`🔵` or `✅`) row whose capability's other children a phase lists (D64), and a capability whose live rows are all built, since PLAN orders work still to do.
- **Order:** foundations and shared formats first (templates, data models, the doc or API others build on); then whatever unblocks the most; last, the end-to-end or migration work that needs everything. Each phase sits after every phase it needs.
- **Blocked by:** for each phase, the phase numbers it needs done first, or `none` (R4.2). Phases with the same blockers can run in parallel; say so in the **Parallel** line.
- **N-ids checked here:** put each N-id in the phase where its check can first run for real (a budget where the doc that has it is first written, an end-to-end check in the last phase). Every N-id lands in at least one phase.
- **Open questions:** an open O-id that blocks a phase goes into that phase's **Why here** ("waits on O2"). Don't plan around a guessed answer.
- **Size:** a phase is one coherent deliverable with one observable **Done when**. If you can't write one check for it, split it; if two phases have the same check, merge them.

Show it, as an AI-generated suggestion, as a table plus one line per phase: number, name, R-ids, N-ids, blocked by, why here, done when. On a re-run, mark frozen phases as "frozen" and show only what changes.

Ask the user to approve, or to move, split, merge or reorder phases (use `AskUserQuestion` with "Approve (Recommended)" first if it's available). Apply their changes and show the result again until they approve. Write nothing before approval.

Done when the user has approved the phase list.

### 3. Write PLAN

Write `docs/PLAN.md` from the template's skeleton:

- Phases table: one row per phase, in number order, status `` `⬜` `` for a new phase.
- One `## NN: <Name>` section per phase that isn't `✅`, with the four fields in the template's order. **Closes** lists each R-id with a few words on what it covers (titles, not acceptance criteria). **Phase doc** links `phases/NN-slug/phase.md` and its tasks folder if the folder exists, else says `not written yet`.
- No task text anywhere (D5): no checklists, no "what to build", no file lists.
- **Not planned:** the Stretch S-ids waiting, and what would move them into a phase.
- `_Last updated_` is today.

Then check the file you wrote:

- `wc -l docs/PLAN.md` is at most 150 (N1.5). If not, shorten the **Closes** and **Why here** text.
- Every In-Scope R-id from step 1 appears in exactly one Phases row, apart from the built ones that need none (§ rules above).
- Every `## ` heading and `- **Label:**` field is the template's, in its order.

Done when all three checks pass and the user has seen the final table.

### 4. Offer JUMPPOINT

Follow the offer protocol in `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` (§ Offer protocol): ask the user whether to update JUMPPOINT now, and only on a yes run update-jumppoint in a subagent. Never write `docs/JUMPPOINT.md` yourself. Done when the user answered and, on a yes, update-jumppoint has run.

## Re-planning

A re-run after REQUIREMENTS changed (R4.3). Before proposing anything, sort every phase in the existing PLAN:

- **Done:** status `✅` in the Phases table.
- **Started:** status anything but `⬜`, or any of its task files has a status other than `⬜` ready.
- **Unstarted:** the rest.

Then:

- **Done and started phases are frozen.** Copy their table row and their `## NN:` section byte for byte: same number, name, R-ids, N-ids, blocked by, text. Never move an R-id into or out of one. The only change ever made to a frozen phase is collapsing a done one (below).
- **Done phases are one line** (D17): a `✅` phase has no `## NN:` section, only its table row. If a done phase still has a section, delete the section and keep the row as is.
- **Unstarted phases** may be re-cut, reordered among themselves or dropped, but keep their numbers where they keep their content. If one has a phase folder already, keep its number and tell the user its phase doc needs to-phase-doc re-run.
- **New R-ids** (in REQUIREMENTS, in no phase, and not among the built ones that need none) go into an unstarted phase or a new one. A new phase takes the next free number: one above the highest phase number ever used, in PLAN or in `docs/phases/`, or in HISTORY (`grep -oE 'Phase [0-9]{2}' docs/HISTORY.md`). Numbers are never reused.
- **Retired R-ids** are removed from unstarted phases. If one sits in a frozen phase, leave it and tell the user.
- A new R-id that only fits a frozen phase (it extends work in flight) still goes to a new or unstarted phase; say so in its **Why here**.

- In step 3, edit the existing `docs/PLAN.md` in place instead of rewriting it: change only unstarted rows and sections, add new ones in number order, collapse done ones, and update `_Last updated_` and **Parallel**. Afterwards, check that every frozen phase's row and section are unchanged.

The AI-generated suggestion in step 2 shows only the changes: new phases, re-cut unstarted ones, and where each new R-id went.
