# 03: HISTORY and GLOSSARY written by grill-requirements

**What to build:** Templates exist for HISTORY (append-only, newest at bottom, fixed entry shape) and GLOSSARY. A first grill-requirements run writes both: one HISTORY entry with the why and rejected alternatives for each D-id, and every domain term from the interview in GLOSSARY.

**Blocked by:** 02

**Covers:** R2.5 (HISTORY link), R2.6, R3.3

**Status:** `🔵` built, not verified (branch `p01-t03-04`)

- [x] A first run in an empty folder leaves REQUIREMENTS, GLOSSARY and HISTORY in `docs/`
- [x] Every D-id greps to exactly one HISTORY entry
- [x] The skill appends to HISTORY without reading it whole
- [x] GLOSSARY holds the domain terms the interview used

_Unverified: on task 04's update run the skill never read `docs/HISTORY.md` and appended with a shell `cat >>`, but the headless test's permission allowlist blocked that write; the entry it prepared was appended by hand to finish the check. A run with the append allowed hasn't been done._
