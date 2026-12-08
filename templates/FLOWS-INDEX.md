# FLOWS-INDEX.md template (`docs/flows/INDEX.md`)

## Rules

- **Path, IDs and layout:** see `CONVENTIONS.md` in this folder. This template doesn't restate them.
- **Always written** (R21.2): every project has `docs/flows/INDEX.md`, even with no flows.
- **Written by:** the skill that first writes the project's docs set, then to-flows, which adds or updates a flow's line in the same change as its flow file (FLOW template).
- **Read by:** JUMPPOINT's doc index links it; to-phase-doc and to-flows read it whole to find flows and the next free F-id. Keep it short enough to read whole.
- **One line per flow:** F-id, kind, file (linked) and purpose, in the format below, sorted by F-id. Purpose is one short clause.
- **With no flows,** the `## Flows` section holds exactly `_None._` and nothing else. The first flow replaces it.
- **Headings:** the `##` heading in the skeleton below is fixed. Write it exactly.
- Update `_Last updated_` on every change.

## Skeleton

```markdown
# <Project name>: Flows

_Last updated: <YYYY-MM-DD>_

## Flows

- **F<n>** · <kind> · [<kind>-<slug>.md](<kind>-<slug>.md) · <purpose>
```
