# 16: merge-docs renumber script

**What to build:** A script that merges two doc sets: one keeps its IDs; the other's R, N, S, X, D, O and F ids and phase numbers move to the next free numbers, and every reference in its docs, phases and tasks is rewritten. It writes the merged set to the repo root `docs/`, appends one HISTORY entry with the full old-to-new map, confirms it by grep, and only then deletes the source sets. It can also rename in-flight phase branches when told to.

**Blocked by:** None (can start immediately)

**Covers:** R19.3, R19.4, N6.3

**Status:** `🟡` in progress (branch `phase/06-skill-refinements-and-new-skills-t16`)

- [ ] R19.3's criterion holds: on the two-set fixture no moved text uses an old ID and every link resolves (unit)
- [ ] R19.4's criterion holds: every renumbered ID greps to its map line (unit)
- [ ] N6.3's criterion holds: with the HISTORY write forced to fail, both sources remain (unit)
- [ ] Phase numbers and, when asked, phase branches are renamed by the map (unit)
