# 07: Cut over from the global grill-requirements

**What to build:** The old grill-requirements in the user's global skills folder is removed once the plugin version passes its checks, so only one version can trigger.

**Blocked by:** 06

**Covers:** R1.4

**Status:** `🔵` built, not verified (branch `build/all-phases`)

- [x] The global copy is gone (removed only after the user confirms) — moved to `~/.claude/skills-backup/` at the user's choice
- [x] Asking to gather requirements triggers the plugin's grill-requirements
- [ ] Phase 01 'done when' in PLAN holds: plugin installs, all templates exist, an empty-folder run produces the three docs

_Unverified:_ the empty-folder run with only this plugin enabled: headless run skipped to save tokens (final review); 01/01 leaves the same check open.
