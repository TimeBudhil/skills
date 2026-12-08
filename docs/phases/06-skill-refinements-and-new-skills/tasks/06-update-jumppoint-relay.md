# 06: update-jumppoint: proposed next step and relay

**What to build:** update-jumppoint works out a proposed next step from the project's state (no phase doc → to-phase-doc; no tasks → to-tasks; phase done and next not grilled → grill-requirements; and so on). Run in a subagent, it first replies with the proposal; the calling window asks the user to write the next step with the proposal as the suggestion, and sends the answer back; the subagent writes JUMPPOINT with the user's next step and replies with its one line. Run by hand, it asks directly.

**Blocked by:** 01

**Covers:** R9.4

**Status:** `🟡` in progress (branch `phase/06-skill-refinements-and-new-skills-t06`)

- [ ] The SKILL lists the state-to-proposal rules and the two-step relay (static check)
- [ ] R9.4's criterion holds: on a fixture, the run states a proposal before writing, and the written Next matches the given answer when it differs from the proposal
- [ ] JUMPPOINT stays within 100 lines and existing update-jumppoint checks pass (N1.1)
