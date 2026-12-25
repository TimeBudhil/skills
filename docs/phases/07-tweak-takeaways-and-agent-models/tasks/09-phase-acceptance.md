# 09: Phase acceptance

**What to build:** The phase's end-to-end check on one fixture project: tweak makes a small behaviour change through a Sonnet agent and updates its row, then a new window resumes from an unmerged branch and shows every suggested next step. The user reviews the drafts of the two new skills. Problems found here are fixed in this task, and so are the changes from that review: tweak takes additions and asks only when unclear, amend adds capabilities, and Claude's ideas are marked as AI-generated suggestions (D70–D73), and tweak checks its own diff before showing it (D74). The user then asked for tweak to work on its own branch with the final say at the end (D56), which rebuilt it.

**Blocked by:** 02, 04, 07, 08

**Covers:** N2.3 (tweak and get-takeaways), N4.1, R11.6

**Status:** `✅` verified (branch `phase/07-tweak-takeaways-and-agent-models`)

- [x] On one fixture, a headless tweak changes a small behaviour through an agent started on Sonnet, and its row and HISTORY entry are right.
- [x] N4.1's criterion holds: a new headless window, given the unmerged branch, names the next phase, its open tasks and their R-ids, having read only JUMPPOINT and the files it links.
- [x] That brief lists every suggested next step with its command.
- [x] The user has reviewed the tweak and get-takeaways drafts, and their changes are in (N2.3). The rebuilt tweak text is not reviewed yet.
- [x] R11.6's criterion holds: a new capability takes the next free R or N number, counting retired ones, and a missing name, requirement, criterion or why writes nothing (`tests/test_amend.py`, `AddCapability`).
- [x] All the pack's unit and static tests pass.
