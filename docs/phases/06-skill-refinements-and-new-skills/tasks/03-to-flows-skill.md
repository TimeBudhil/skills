# 03: to-flows skill

**What to build:** Add `/to-flows`: it writes or updates one flow file from the FLOW template, from the user's description, a wireframe or a prototype, and adds or updates its line in `docs/flows/INDEX.md`. New F-ids take the next free number across all flow files and HISTORY. It runs alone or in a subagent from a brief, and asks nothing when the brief already settles the flow.

**Blocked by:** 02

**Covers:** R21.1, R21.2, R21.3

**Status:** `🟡` in progress (branch `phase/06-skill-refinements-and-new-skills-t03`)

- [ ] R21.3's criterion holds: `/to-flows` alone on a fixture writes a valid flow file and its INDEX line
- [ ] R21.1's criterion holds: the file matches the FLOW template and `grep F<n>.<m> docs/` finds the step
- [ ] A second flow takes the next free F-id; an update keeps its F-ids
- [ ] Run from a brief only, it writes the flow without asking a question
- [ ] No outside skill is called (N3.2 static check)
