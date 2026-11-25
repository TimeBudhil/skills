# Task file template (`docs/phases/NN-slug/tasks/NN-slug.md`)

## Rules

- **Path, IDs, status tags and the archive rule:** see `CONVENTIONS.md` in this folder. This template doesn't restate them.
- **Written by:** to-tasks, one file per task, after the user approves the breakdown. A re-run never touches a claimed or done task. update-status edits the Status line; the implementer ticks the checklist.
- **Read by:** implement-phase and its implementers, whole, for the task they build; update-status and gather-jumppoint only the Status line (grep `**Status:**`).
- **Budget:** one context window of work. If the checklist needs more than about six items, split the task.
- **Fields:** the title and the four `**Label:**` fields in the skeleton below are fixed. Write them all, in this order, with this exact text, then the checklist.
- **One task is one vertical slice:** demoable or verifiable on its own (R6.2). Blocked by names task numbers within the same phase, or `None (can start immediately)`.
- **Covers** names the R and N ids (children where possible) this task delivers. A partial cover says which part in brackets.
- **Status line:** exactly one tag, then its word, then the branch once claimed:
  - `` `⬜` ready `` – not started, free to claim.
  - `` `🟡` in progress (branch `<name>`) `` – the claim (D10). Another window skips it.
  - `` `🔵` built, not verified (branch `<name>`) `` – done, but some check couldn't run.
  - `` `✅` verified (branch `<name>`) `` – every checklist item ran and passed.
- **Checklist:** one observable pass/fail check per line. Tick an item only when its check ran and passed. For each unticked item on a `🔵` task, add one `_Unverified:_` line under the checklist saying why it couldn't run.
- **Deleted when the phase is archived** (see the archive rule).

## Skeleton

```markdown
# <NN>: <Title>

**What to build:** <the behaviour this slice delivers, end to end, in a few sentences>

**Blocked by:** <task NNs, or "None (can start immediately)">

**Covers:** <R-ids and N-ids>

**Status:** `<tag>` <ready | in progress | built, not verified | verified> <(branch `name`) once claimed>

- [ ] <observable pass/fail check>
- [ ] <observable pass/fail check>

_Unverified:_ <only on a `🔵` task: which unticked item, and why it couldn't run>
```
