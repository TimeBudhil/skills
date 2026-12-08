# 17: merge-docs skill

**What to build:** Add `/merge-docs`: it checks first and asks (is each source in the pack's layout, if not offer restructure; any live phases; each JUMPPOINT's state), with the user having the final say. It asks which set keeps its IDs, suggesting the larger, runs the renumber script, merges into the repo root `docs/`, and asks about each GLOSSARY term the two sets define differently.

**Blocked by:** 16

**Covers:** R19.1, R19.2, R19.5

**Status:** `✅` verified (branch `phase/06-skill-refinements-and-new-skills`)

- [x] R19.1's criterion holds: after a fixture run, root `docs/` holds one standard set and the source `docs/` folders are gone
- [x] R19.2's criterion holds: a source not in the pack's layout is restructured before the merge
- [x] R19.5's criterion holds: each clashing term is asked once and the merged GLOSSARY has one row per term
- [x] The live-phase and JUMPPOINT checks are asked before any change (static check)

