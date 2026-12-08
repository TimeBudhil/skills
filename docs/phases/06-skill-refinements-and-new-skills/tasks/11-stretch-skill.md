# 11: stretch skill

**What to build:** Add `/stretch`: it reads only REQUIREMENTS' Stretch section by grep, lists every live S item with its line and "why stretch" (or says there are none), and changes no file. The user picks items to promote; each goes to amend as a Stretch to In-Scope move.

**Blocked by:** None (can start immediately)

**Covers:** R15.1, R15.2

**Status:** `🟡` in progress (branch `phase/06-skill-refinements-and-new-skills-t11`)

- [x] R15.1's criterion holds: on a fixture, output names every non-retired S-id and no file changes
- [x] The SKILL reads REQUIREMENTS only by grep or section (no-whole-read check passes)
- [x] With no live S items it says so
- [x] R15.2's criterion holds: a picked S-id ends retired with a new R-id written by amend
