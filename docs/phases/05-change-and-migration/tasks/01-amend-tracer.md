# 01: amend tracer

**What to build:** amend takes an ID and a change, confirms the new wording with the user, edits the row in place with its ID kept, and appends one HISTORY entry with the old text, the new text and the why. It asks for the why if none was given. It appends to HISTORY without reading it whole.

**Blocked by:** None (can start immediately)

**Covers:** R11.1, R11.2, N1.2

**Status:** `🟡` in progress (branch `phase/05-change-and-migration-t01`)

- [x] The changed row keeps its ID
- [x] One HISTORY entry holds the old and new text and the why
- [x] The transcript shows no whole-file read of HISTORY
