# 04: grill-requirements update mode

**What to build:** When JUMPPOINT, REQUIREMENTS or code exist, grill-requirements reads them first and only asks about gaps, changes and untestable items. Existing IDs never change. New items take the next free ID, and removed ones are marked retired.

**Blocked by:** 03

**Covers:** R3.2, N2.2

**Status:** `✅` verified (branch `p01-t03-04`)

- [x] On a fixture with an existing REQUIREMENTS.md, a re-run keeps every existing ID unchanged
- [x] A requested bucket move retires the old ID and adds a new one; no ID is reused
- [x] On a fixture with code, existing features are proposed with a status tag in the first round

_Note: the fixture's one test couldn't run headless, so the first round proposed `🟡` tags, not `✅`; the tag-with-feature behaviour is what was checked._
