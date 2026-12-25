# PLAN.md template

## Rules

- **Path, IDs, status tags and the archive rule:** see `CONVENTIONS.md` in this folder. This template doesn't restate them.
- **Written by:** to-plan (whole file on first run; a re-run edits only unstarted phases and adds new ones with the next free number). update-status sets the Status column. Until those exist, by hand.
- **Read by:** to-plan whole; every other skill and session only the current phase's section (by its `## NN:` heading) and the Phases table.
- **Budget:** at most 150 lines (N1.5, D17).
- **Headings:** the `##` headings and the `- **Label:**` fields in the skeleton below are fixed. Write them all, in this order, with this exact text. There is one `## NN: <Name>` section per phase that isn't done, in phase order.
- **No task text** (D5). Tasks live only in task files; PLAN links to the folder.
- **Phases table:** every In-Scope R-id with work to do appears in exactly one phase row (R4.1); a built (`🔵` or `✅`) row added under a capability a phase already lists, or whose children it lists, counts there and needs no edit (D64), and a capability whose live rows are all built needs no phase. Blocked by lists phase numbers or `none` (R4.2). Status is the phase's roll-up of its tasks (`⬜` until it has any).
- **Started and done phases are frozen:** their numbers and R-ids never change on a re-run (R4.3).
- **A done phase is one line** (D17): when it's archived its `## NN:` section is deleted and its table row is all that's left, with status `✅`.
- **Not planned** says which Stretch items are waiting and what would give them a phase.

## Skeleton

```markdown
# <Project name>: Plan

Ordered phases of R-ids from [REQUIREMENTS.md](REQUIREMENTS.md). No task text here; tasks live in `phases/NN-slug/tasks/`.

_Last updated: <YYYY-MM-DD>_

## Phases

| # | Phase | R-ids | N-ids checked here | Blocked by | Status |
|---|---|---|---|---|---|
| <NN> | <Name> | <R-ids> | <N-ids> | <phase NNs or none> | `<tag>` |

**Parallel:** <which phases can run at the same time, and once what is done>

## <NN>: <Name>

- **Closes:** <R-ids, each with a few words on what it covers>
- **Why here:** <why this phase sits at this position: what it needs and what needs it>
- **Done when:** <one observable check for the whole phase>
- **Phase doc:** [phases/<NN-slug>/phase.md](phases/<NN-slug>/phase.md) · [<n> tasks](phases/<NN-slug>/tasks/) <or "not written yet">

## Not planned

<Stretch S-ids waiting, and what moves them into a phase.>
```
