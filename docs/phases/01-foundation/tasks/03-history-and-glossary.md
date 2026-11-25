# 03: HISTORY and GLOSSARY written by grill-requirements

**What to build:** Templates exist for HISTORY (append-only, newest at bottom, fixed entry shape) and GLOSSARY. A first grill-requirements run writes both: one HISTORY entry with the why and rejected alternatives for each D-id, and every domain term from the interview in GLOSSARY.

**Blocked by:** 02

**Covers:** R2.5 (HISTORY link), R2.6, R3.3

**Status:** ready

- [ ] A first run in an empty folder leaves REQUIREMENTS, GLOSSARY and HISTORY in `docs/`
- [ ] Every D-id greps to exactly one HISTORY entry
- [ ] The skill appends to HISTORY without reading it whole
- [ ] GLOSSARY holds the domain terms the interview used
