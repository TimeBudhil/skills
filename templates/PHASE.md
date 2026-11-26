# Phase doc template (`docs/phases/NN-slug/phase.md`)

## Rules

- **Path, IDs, status tags and the archive rule:** see `CONVENTIONS.md` in this folder. This template doesn't restate them.
- **Written by:** to-phase-doc, for one phase at a time, from that phase's PLAN section, its R rows and D-ids (by grep), GLOSSARY and the code. It never writes a done phase, and warns before rewriting one whose tasks exist. update-status updates the status in the meta line.
- **Read by:** to-tasks whole; implement-phase and the implementers it starts, whole, for the phase they build; gather-jumppoint only the meta line.
- **Budget:** none fixed; one line per user story and per decision keeps it lean.
- **Headings:** the `##` headings in the skeleton below are fixed. Write them all, in this order, with this exact text. Never add, rename or reorder one. A section with nothing in it keeps its heading and says `_None._`.
- **Meta line** (the line under the title) names every R-id the phase closes, the N-ids it checks, the D-ids it relies on, its blockers (phase numbers or `none`), optionally the phases it can run in parallel with, and the phase's status tag. It matches the phase's PLAN row.
- **Every decision is a D-id.** Implementation Decisions may explain how a decision is applied, but any choice between real alternatives that isn't a D-id yet is asked and recorded first (D14).
- **Use GLOSSARY terms.** User stories and decisions use the words in GLOSSARY.md.
- **Deleted when the phase is archived** (see the archive rule).

## Skeleton

```markdown
# Phase <NN>: <Name>

_Written <YYYY-MM-DD> · closes <R-ids> · checks <N-ids> · decisions <D-ids> · blocked by: <phase NNs or none> · status `<tag>`_

## Problem Statement

<What's wrong or missing today, from the user's point of view.>

## Solution

<What this phase delivers, in a paragraph.>

## User Stories

1. As <a user>, I want <something>, so that <why> (<R-id>).

## Implementation Decisions

- **<Topic>:** <how it's built, naming the D-ids it applies>.

## Testing Decisions

- **Seam:** <the public boundary tests run at, and what a good test checks there>.
- **Fixtures:** <the throwaway projects or inputs the tests use>.
- **Checks:** <one bullet per check, each tied to an R-id or N-id>.
- **Acceptance for the phase:** <the PLAN section's "Done when", as one observable check>.
- **Prior art:** <similar tests in the codebase, or "none">.

## Out of Scope

- <What this phase doesn't do, and where it's done instead.>

## Further Notes

- <Anything else an implementer needs, or `_None._`>
```
