# 02: implement-phase tracer: one window, whole phase

**What to build:** implement-phase, adapted from Pocock's implement-spec, takes a phase number and works its frontier one task at a time on the phase's integration branch: claim through update-status, build with tdd, set 🔵 or ✅ honestly, then move to the next frontier task until none is left. It stops and asks when a task needs an unrecorded decision.

**Blocked by:** 01

**Covers:** R7.1 (whole phase), R7.2, R7.4

**Status:** `✅` verified (branch `p04-t02`)

- [x] On a fixture with tasks A, B and C (C blocked by A and B), C starts only after A and B are ✅
- [x] Each task is claimed before work and its status is current after
- [x] Commits land only on the integration branch, never the default branch
