# 08: implement-phase: unmerged blockers, parallel phases and dev-flow override

**What to build:** When a phase it builds is blocked by a phase that is built but not on main, implement-phase asks each time: wait, or branch from the blocker's phase branch. Phases PLAN marks parallel each branch from main. When the project has a `docs/flows/dev-*.md` override, implement-phase follows its steps where they differ from the default.

**Blocked by:** 07

**Covers:** R7.8, R7.9, R2.9 [override followed]

**Status:** `🟡` in progress (branch `phase/06-skill-refinements-and-new-skills-t08`)

- [x] R7.8's criterion holds: with an unmerged blocker the question is asked; on stack, the phase branch starts from the blocker's branch (unit)
- [x] R7.9's criterion holds: two parallel phases on a fixture each branch from main (unit)
- [ ] With a dev-flow override fixture, the run follows the override (R2.9's criterion)
- [x] Existing implement-phase script tests still pass

_Unverified:_ the dev-flow override item: the script half passes by unit test (`status` names each `docs/flows/dev-*.md`; `claim --base` starts the phase branch where an override says) and SKILL.md's step-1 rule passes by static test, but whether a run actually follows an override is agent behaviour that only a headless implement-phase run can show, and that run was skipped to save usage after the limit was hit.
