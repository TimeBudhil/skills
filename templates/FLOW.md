# FLOW.md template (`docs/flows/<kind>-<slug>.md`)

## Rules

- **Path, IDs, status tags and the archive rule:** see `CONVENTIONS.md` in this folder (the F row of § IDs, and § Layout). This template doesn't restate them.
- **One flow per file** (D36), named `docs/flows/<kind>-<slug>.md`. `kind` is `user` (what a user does in the product), `dev` (how the project is built and shipped; a `dev-*.md` overrides CONVENTIONS § Dev flow for the steps it covers) or another one-word kind the project needs. `slug` follows CONVENTIONS' slug rule.
- **Written by:** to-flows, from the user's description, a wireframe or a prototype, or from a grill-requirements brief in a subagent (D38). It writes the flow file and its `docs/flows/INDEX.md` line together (FLOWS-INDEX template).
- **Read by:** to-phase-doc, only the steps that name the phase's R-ids (grep the R-id in `docs/flows/`); skills following the dev flow read any `dev-*.md` whole.
- **F-id:** the flow's ID is `F<n>`, the next free F number across all flow files (D37): one more than the highest ever used in `docs/flows/` and HISTORY. Never renumbered, never reused.
- **Steps:** numbered `F<n>.<m>` from 1, one action per step, and each step names the R or D ids it relies on, in brackets at the end. A step with nothing to cite names the closest R-id or is cut.
- **Headings:** the `#` title and the `##` headings in the skeleton below are fixed. Write them all, in this order, with this exact text. Never add, rename or reorder one.
- **Updating:** edit steps in place and keep their numbers; a dropped step's line becomes `_Retired YYYY-MM-DD._`, and a new step takes the next free `F<n>.<m>`. Bump `_Last updated_`.

## Skeleton

```markdown
# F<n>: <Flow name>

_Last updated: <YYYY-MM-DD>_

## Kind

<user | dev | another one-word kind>

## Trigger

<what starts the flow, in one line>

## Steps

1. **F<n>.1:** <one action> (R<x.y>)
2. **F<n>.2:** <one action> (R<x.y>, D<z>)

## End state

<what is true when the flow ends, in one line>
```
