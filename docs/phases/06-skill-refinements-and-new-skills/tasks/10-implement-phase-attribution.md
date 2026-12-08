# 10: implement-phase calls the attribution script before pushing

**What to build:** In the push + PR and push + watch CI + merge modes, implement-phase runs the attribution script on the phase branch before `git push`, and reports what it cleaned or listed. In the by-hand mode it tells the user to run it before pushing.

**Blocked by:** 07, 09

**Covers:** R22.2

**Status:** `🟡` in progress (branch `phase/06-skill-refinements-and-new-skills-t10`)

- [x] R22.2's criterion holds: a push-mode run on a fixture with a flagged commit calls the script before `git push` and the pushed branch has no flagged unpushed commit (unit)
- [x] The by-hand report names the script command
- [x] No git hook is installed (static check)
