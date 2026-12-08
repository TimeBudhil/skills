# 08: implement-phase: unmerged blockers, parallel phases and dev-flow override

**What to build:** When a phase it builds is blocked by a phase that is built but not on main, implement-phase asks each time: wait, or branch from the blocker's phase branch. Phases PLAN marks parallel each branch from main. When the project has a `docs/flows/dev-*.md` override, implement-phase follows its steps where they differ from the default.

**Blocked by:** 07

**Covers:** R7.8, R7.9, R2.9 [override followed]

**Status:** `🟡` in progress (branch `phase/06-skill-refinements-and-new-skills-t08`)

- [ ] R7.8's criterion holds: with an unmerged blocker the question is asked; on stack, the phase branch starts from the blocker's branch (unit)
- [ ] R7.9's criterion holds: two parallel phases on a fixture each branch from main (unit)
- [ ] With a dev-flow override fixture, the run follows the override (R2.9's criterion)
- [ ] Existing implement-phase script tests still pass
