# 04: grill-requirements update mode

**What to build:** When JUMPPOINT, REQUIREMENTS or code exist, grill-requirements reads them first and only asks about gaps, changes and untestable items. Existing IDs never change. New items take the next free ID, and removed ones are marked retired.

**Blocked by:** 03

**Covers:** R3.2, N2.2

**Status:** ready

- [ ] On a fixture with an existing REQUIREMENTS.md, a re-run keeps every existing ID unchanged
- [ ] A requested bucket move retires the old ID and adds a new one; no ID is reused
- [ ] On a fixture with code, existing features are proposed with a status tag in the first round
