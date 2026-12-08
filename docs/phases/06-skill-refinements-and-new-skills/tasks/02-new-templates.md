# 02: New templates: VISUAL-IDENTITY, FLOW, flow INDEX

**What to build:** Add three templates to the shared templates folder: VISUAL-IDENTITY (fixed headings for principles, tokens, layout, how it was picked; a 60-line budget), FLOW (one flow per file: F-id, kind, trigger, numbered steps each naming the R or D ids it relies on, end state; file name `<kind>-<slug>.md`) and FLOWS-INDEX (one line per flow, or `_None._`). The JUMPPOINT template's doc index gets a row for flows/INDEX.md and a row for VISUAL-IDENTITY.md when it exists.

**Blocked by:** 01

**Covers:** R18.1, R18.3 [JUMPPOINT index], R21.1 [template], R21.2 [template], R21.6 [JUMPPOINT link], N1.6 [budget rule]

**Status:** `🟡` in progress (branch `phase/06-skill-refinements-and-new-skills-t02`)

- [ ] R18.1's criterion holds: VISUAL-IDENTITY template exists with fixed headings and a budget rule of at most 60 lines
- [ ] FLOW template has fixed headings, the F-id and step rules, and the file naming rule
- [ ] FLOWS-INDEX template has the one-line-per-flow format and the `_None._` rule
- [ ] JUMPPOINT template's doc index has rows for flows/INDEX.md and (conditionally) VISUAL-IDENTITY.md
- [ ] Static rule checks pass for the three new templates
