# 07: Cut over from the global grill-requirements

**What to build:** The old grill-requirements in the user's global skills folder is removed once the plugin version passes its checks, so only one version can trigger.

**Blocked by:** 06

**Covers:** R1.4

**Status:** `✅` verified (branch `build/all-phases`)

- [x] The global copy is gone (removed only after the user confirms) — moved to `~/.claude/skills-backup/` at the user's choice
- [x] Asking to gather requirements triggers the plugin's grill-requirements
- [x] Phase 01 'done when' in PLAN holds: plugin installs, all templates exist, an empty-folder run produces the three docs
