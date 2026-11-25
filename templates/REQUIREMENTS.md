# REQUIREMENTS.md template

## Rules

- **Path:** `docs/REQUIREMENTS.md` in the project.
- **Written by:** grill-requirements.
- **Read by:** later skills, by grepping the IDs they need. Never read whole except by grill-requirements in update mode.
- **Budget:** none; one row per testable behaviour keeps it lean.
- **Headings:** the `##` headings in the skeleton below are fixed. Write them all, in this order, with this exact text. Never add, rename or reorder one. A section with nothing in it keeps its heading and says `_None._`.

**The four buckets.** Every requirement lands in exactly one:

- **In-Scope:** committed. The thing ships with all of it.
- **Stretch:** nice to have if time allows. Nobody is blocked if it slips.
- **Out-of-Scope:** explicitly not happening. Each item carries a one-line reason, so the question doesn't come back.
- **Non-functional:** quality bars that cut across features (speed, security, accessibility, etc.).

**Two levels of IDs.**

- **Capability** (`R1`, `R2`, …): a broad thing the system does ("User accounts").
- **Specific requirement** (`R1.1`, `R1.2`, …): one concrete, testable behaviour under it ("Reset password via emailed link").
- Non-functional IDs use `N1`, `N1.1`. Stretch and Out-of-Scope items use `S1`, `X1`, and may stay at the capability level.
- In update mode, IDs never change; new items take the next free ID.

**Acceptance criteria.** Every In-Scope and Non-functional specific requirement has a one-line, observable pass/fail check ("Reset link arrives within 1 minute"). Stretch and Out-of-Scope items can stay loose.

**Status tags** (existing codebases only; with no codebase, omit the Status column and capability tags):

- `✅ existing`: built and working as required.
- `🟡 partial`: started or working but short of the requirement. Add a note on what's missing.
- `⬜ new`: not built.

A capability's tag summarizes its children: `✅` only if every child is `✅`, `⬜` only if every child is `⬜`, otherwise `🟡`.

## Skeleton

```markdown
# <Project name>: Requirements

_Last updated: <YYYY-MM-DD>_

## Summary

**Problem:** <one or two sentences>
**Users:** <who uses it and in what situation>
**Success looks like:** <measurable outcome where possible>
**Constraints:** <deadline, budget, team, mandated tech: or "None stated">

## In-Scope

### R1: <Capability name> `<tag>`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R1.1 | <one behaviour> | <observable pass/fail check> | `<tag>` |
| R1.2 | ... | ... | `<tag>` |

### R2: ...

## Stretch

- **S1: <name>**: <one line>. _Why stretch:_ <reason>
- **S2: ...**

## Out-of-Scope

- **X1: <name>**: <reason it's excluded>
- **X2: ...**

## Non-functional

### N1: <Area, e.g. Performance>

| ID | Requirement | Acceptance criterion |
|----|-------------|----------------------|
| N1.1 | <quality bar> | <how to measure it> |

### N2: ...

_Skipped areas:_ <area: reason>, <area: reason>

## Open Questions

- <question>: <who decides / what it blocks>
```
