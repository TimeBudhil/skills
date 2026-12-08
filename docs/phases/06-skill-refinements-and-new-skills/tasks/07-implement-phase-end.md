# 07: implement-phase: JUMPPOINT on the phase branch and merge modes

**What to build:** After archiving, implement-phase runs update-jumppoint with the relay and commits JUMPPOINT on the phase branch through its script, never on the default branch, in place of the offer. Then it reads the project's merge-mode decision (last `Merge mode:` match; none means by hand) and acts: by hand stops and reports; push + PR pushes and opens a PR with `gh`; push + watch CI + merge also watches CI and merges only on green, and stops with the failure shown on red or pending, attempting no fix.

**Blocked by:** 01, 06

**Covers:** R7.6, R7.7, N6.4

**Status:** `🟡` in progress (branch `phase/06-skill-refinements-and-new-skills-t07`)

- [x] R7.6's criterion holds: on the finished-phase fixture, `git diff <default>..phase/NN-slug` includes JUMPPOINT
- [x] No merge-mode decision behaves as by hand: nothing pushed
- [x] Unit tests with a bare remote and stubbed `gh`: each mode runs exactly its steps
- [x] N6.4's criterion holds: red or pending CI stops with no merge and no fix attempted
- [x] Existing implement-phase script tests still pass
