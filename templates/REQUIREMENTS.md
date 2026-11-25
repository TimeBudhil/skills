# REQUIREMENTS.md template

## Rules

- **Path, IDs, status tags, retiring and HISTORY entries:** see `CONVENTIONS.md` in this folder. This template doesn't restate them.
- **Written by:** grill-requirements. Later skills that change requirements or decisions follow the same rules.
- **Read by:** later skills, by grepping the IDs they need. Never read whole, except by grill-requirements in update mode.
- **Budget:** none; one row per testable behaviour and one line per decision keep it lean.
- **Headings:** the `##` headings in the skeleton below are fixed. Write them all, in this order, with this exact text. Never add, rename or reorder one. A section with nothing in it keeps its heading and says `_None._`.

**The four buckets.** Every requirement lands in exactly one:

- **In-Scope (R):** committed. The thing ships with all of it.
- **Stretch (S):** nice to have if time allows. Nobody is blocked if it slips.
- **Out-of-Scope (X):** explicitly not happening. Each item carries a one-line reason, so the question doesn't come back.
- **Non-functional (N):** quality bars that cut across features (speed, security, accessibility, etc.).

**Two levels for R and N.** A capability (`R1`, `N1`) is a broad thing the system does or a quality area ("User accounts", "Performance"). Its children (`R1.1`, `N1.1`) are each one concrete, testable behaviour or bar ("Reset password via emailed link"). S and X items may stay at one level.

**Acceptance criteria.** Every R and N child has a one-line, observable pass/fail check ("Reset link arrives within 1 minute"). S and X items can stay loose.

**Status.** Every R and N capability heading and child row carries one status tag, on every project. A capability's tag is the roll-up of its children's.

**Decisions (D).** One line each: what was decided, not why. The why and the rejected alternatives go to HISTORY under the same D-id. Record a decision whenever the user picks between real alternatives that shape the build (stack, storage, architecture, a scope trade-off).

**Open Questions (O).** One line each: the question, then who decides or what it blocks. When none are open, write `_None open._`

## Skeleton

```markdown
# <Project name>: Requirements

_Last updated: <YYYY-MM-DD>_

## Summary

**Problem:** <one or two sentences>
**Users:** <who uses it and in what situation>
**Success looks like:** <measurable outcome where possible>
**Constraints:** <deadline, budget, team, mandated tech: or "None stated">

**Status tags:** `⬜` new · `🟡` partial · `🔵` built, not verified · `✅` verified.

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

### N1: <Area, e.g. Performance> `<tag>`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| N1.1 | <quality bar> | <how to measure it> | `<tag>` |

### N2: ...

_Skipped areas:_ <area: reason>, <area: reason>

## Decisions

- **D1:** <what was decided, in one line>
- **D2:** ...

## Open Questions

- **O1:** <question>: <who decides / what it blocks>
```
