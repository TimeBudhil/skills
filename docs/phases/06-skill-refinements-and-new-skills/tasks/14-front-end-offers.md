# 14: Front-end offers and to-phase-doc reads

**What to build:** prototype's UI branch offers to write or update VISUAL-IDENTITY after a variant is picked, and prototype offers to-flows when a run settled a flow. No skill requires VISUAL-IDENTITY. to-phase-doc reads VISUAL-IDENTITY for phases that touch UI when it exists, and cites the F-steps that name the phase's R-ids.

**Blocked by:** 02, 03, 13

**Covers:** R16.4, R18.2, R18.3 [to-phase-doc], R21.5 [prototype], R21.6 [to-phase-doc], N1.6

**Status:** `🟡` in progress (branch `phase/06-skill-refinements-and-new-skills-t14`)

- [x] R16.4's criterion holds: the offer is asked after a pick, and on yes the doc matches its template
- [x] N1.6's criterion holds: a written VISUAL-IDENTITY is at most 60 lines
- [x] R18.2's criterion holds: no SKILL.md requires VISUAL-IDENTITY (static check)
- [x] to-phase-doc's SKILL reads VISUAL-IDENTITY conditionally and cites matching F-steps (static check)
- [x] prototype states the to-flows offer (static check)
