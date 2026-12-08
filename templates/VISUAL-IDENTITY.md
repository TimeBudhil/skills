# VISUAL-IDENTITY.md template

## Rules

- **Path:** `docs/VISUAL-IDENTITY.md`. IDs and the rest of the layout: see `CONVENTIONS.md` in this folder. This template doesn't restate them.
- **Optional** (D34, R18.2): no skill requires it, and a project with no front end never has one. Front-end skills (prototype's UI branch, wireframe) offer to write or update it after the user picks a look.
- **Written by:** prototype or wireframe, after a yes to that offer; by hand otherwise. Each write replaces the section it changes and bumps `_Last updated_`.
- **Read by:** to-phase-doc, whole, only for phases that touch UI (R18.3); JUMPPOINT's doc index lists it only when it exists.
- **Budget:** at most 60 lines (N1.6). Check with `wc -l` after every write. Name values, don't explain them; a screen-by-screen spec belongs in a phase doc, not here.
- **Headings:** the `##` headings in the skeleton below are fixed. Write them all, in this order, with this exact text. Never add, rename or reorder one.
- **Principles:** three to five one-line rules a new screen must follow (for example "one primary action per screen").
- **Tokens:** the named values a screen may use, grouped as Colour, Type and Spacing. A screen uses only these.
- **Layout:** the grid, breakpoints and the recurring page shapes, one line each.
- **How it was picked:** the prototype folder, Figma link or variant chosen, with the D-id or HISTORY entry that records the pick.

## Skeleton

```markdown
# <Project name>: Visual identity

_Last updated: <YYYY-MM-DD>_

## Principles

- <one-line rule a new screen must follow>

## Tokens

- **Colour:** <name> `<value>`, <name> `<value>`, …
- **Type:** <family>; sizes <name> `<value>`, …; weights <values>
- **Spacing:** base `<value>`; scale <values>; radius `<value>`

## Layout

- <grid, breakpoints, or a recurring page shape, one line each>

## How it was picked

- <prototype folder or Figma link, the variant chosen, and its D-id or HISTORY entry>
```
