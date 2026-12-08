# 04: grill-requirements: merge mode and flow questions

**What to build:** grill-requirements asks how a finished phase reaches main when no merge-mode decision exists, defaulting to by hand, and records it as a D-id in the fixed wording. It adds a step with designated flow questions; the answers go in a brief to one to-flows subagent, run the way the offer protocol runs update-jumppoint. With no flows, `docs/flows/INDEX.md` is still written as `_None._`.

**Blocked by:** 01, 03

**Covers:** R3.5, R21.4, R21.2 [empty project]

**Status:** `🟡` in progress (branch `phase/06-skill-refinements-and-new-skills-t04`)

- [ ] R3.5's criterion holds: a first run in an empty folder leaves exactly one `Merge mode:` decision
- [ ] A re-run with the decision present doesn't ask about merge mode
- [ ] R21.4's criterion holds: a run that named flows leaves one flow file per flow; the main context loads only the subagent's result line
- [ ] R21.2's criterion holds: an empty-folder run with no flows leaves INDEX.md saying `_None._`
- [ ] Existing grill-requirements checks still pass
