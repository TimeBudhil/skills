# 03: HISTORY and GLOSSARY written by grill-requirements

**What to build:** Templates exist for HISTORY (append-only, newest at bottom, fixed entry shape) and GLOSSARY. A first grill-requirements run writes both: one HISTORY entry with the why and rejected alternatives for each D-id, and every domain term from the interview in GLOSSARY.

**Blocked by:** 02

**Covers:** R2.5 (HISTORY link), R2.6, R3.3

**Status:** `🔵` built, not verified (branch `p01-t03-04`)

- [x] A first run in an empty folder leaves REQUIREMENTS, GLOSSARY and HISTORY in `docs/`
- [x] Every D-id greps to exactly one HISTORY entry
- [ ] The skill appends to HISTORY without reading it whole
- [x] GLOSSARY holds the domain terms the interview used

_Unverified: "appends to HISTORY without reading it whole" is checked on task 04's update run (a first run has no HISTORY to append to)._
