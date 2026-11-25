# 05: review-phase skill

**What to build:** The pack's review-phase skill, recreated from Pocock's code-review, reviews a phase's integration branch since it split off, on two axes: spec (phase doc, tasks, R rows and their acceptance criteria) and standards (the project's documented conventions). Every finding names a file and the R-id or task it breaks. It can be called on its own.

**Blocked by:** None (can start immediately)

**Covers:** R14.1

**Status:** `✅` verified (branch `p04-t05`)
- [x] A planted skipped acceptance item is reported with its R-id and file
- [x] A planted convention break is reported under standards
- [x] Runs with only this plugin enabled
