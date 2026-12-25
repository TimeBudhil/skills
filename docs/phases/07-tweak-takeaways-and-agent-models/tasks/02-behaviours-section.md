# 02: Behaviours replace user stories

**What to build:** The phase doc template has a Behaviours section where User Stories was: one line per edge case the R rows don't already state, each with its R-id, or `_None._` (D59). to-phase-doc writes it, reports the number of behaviours instead of stories, and looks for missing decisions in it. to-tasks takes edge cases for its checklists from it. amend's wording, the README and the phase doc checker match.

**Blocked by:** None (can start immediately)

**Covers:** R5.4

**Status:** `🟡` in progress (branch `phase/07-tweak-takeaways-and-agent-models-t02`)

- [ ] The template's headings include Behaviours and not User Stories, and its rules say what a line holds.
- [ ] Searching skills, templates and README for user stories finds nothing (R5.4's criterion).
- [ ] The phase doc checker passes on phase 07's own phase doc.
- [ ] The checker fails on a doc whose Behaviours line names no R-id, and accepts a section that says `_None._`.
- [ ] All the pack's unit and static tests pass.
