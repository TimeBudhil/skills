# 15: wireframe skill

**What to build:** Add `/wireframe`: a low-fidelity prototype of the flows the user lists, with greyscale boxes, labels and links between screens and no styling, costing fewer tokens than prototype. It uses Figma when any Figma MCP tool is available, else writes HTML to `prototypes/<slug>/` at the root (gitignored). It leaves one HISTORY line with the link or folder and the flows it settled, then offers to-flows (when a flow was settled) and grill-requirements. No skill requires it.

**Blocked by:** 03

**Covers:** R17.1, R17.2, R17.3, R21.5 [wireframe]

**Status:** `🟡` in progress (branch `phase/06-skill-refinements-and-new-skills-t15`)

- [ ] R17.1's criterion holds: output has no colour, font or image styling; with no Figma tools a run writes HTML and doesn't fail
- [ ] R17.2's criterion holds: the docs/ diff after a run is one HISTORY entry
- [ ] R17.3's criterion holds: no SKILL.md requires a wireframe run (static check)
- [ ] The SKILL states the to-flows and grill-requirements offers
