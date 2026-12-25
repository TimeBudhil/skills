# 05: Suggested next steps in JUMPPOINT

**What to build:** update-jumppoint proposes 3–4 next steps from the project's state, each with its exact command. One question goes to the user: their pick or own text is the main step, and the rest are written as alternatives, at most three (D60, D67). Run in a subagent, it sends the proposals in its first reply, and the calling window asks (D48). The offer protocol's relay and implement-phase's (D30) both change. gather-jumppoint's brief shows every suggested step, and still briefs a JUMPPOINT in the old form. The README rows of both skills match.

**Blocked by:** None (can start immediately)

**Covers:** R9.5, R10.2, N1.1

**Status:** `🟡` in progress (branch `phase/07-tweak-takeaways-and-agent-models-t05`)

- [x] R9.5's criterion holds: a written JUMPPOINT has one main step and 2–3 alternatives, each with a command.
- [x] N1.1's criterion holds: that file is at most 100 lines.
- [x] When the user's own text replaces every proposal, it is the main step and at most three proposals are kept as alternatives.
- [x] When every phase is `✅`, Next still has a main step and alternatives.
- [x] R10.2's criterion holds, and gather-jumppoint's instructions cover a JUMPPOINT with one next action.
- [x] The offer protocol, implement-phase's relay and update-jumppoint describe the same relay in a static check, and all the pack's tests pass.
