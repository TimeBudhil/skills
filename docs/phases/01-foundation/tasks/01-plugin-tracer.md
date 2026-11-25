# 01: Plugin and grill-requirements tracer

**What to build:** The repo installs as a Claude Code plugin from a local marketplace. Its grill-requirements, run in an empty folder, interviews and writes `docs/REQUIREMENTS.md` from the shared REQUIREMENTS template, which it reaches through the plugin root. This is the thinnest path through manifest, shared template and skill.

**Blocked by:** None (can start immediately)

**Covers:** R1.1, R2.1 (REQUIREMENTS template only), R2.2, R3.1

**Status:** `🔵` built, not verified (branch `p01-t01-02`): one check unverified

- [x] `/plugin marketplace add` on the repo, then install, lists grill-requirements under the plugin's namespace
- [ ] In an empty folder with only this plugin enabled, a run writes `docs/REQUIREMENTS.md`
- [x] The output's headings match the shared template, and the skill's instructions contain none of them
- [x] Editing a heading in a scratch copy of the template changes the next run's output

_Unverified:_ "only this plugin enabled" could not be isolated here: an empty config dir has no login and `--bare` needs an API key, so the fixture run had the author's other plugins and the old global grill-requirements loaded. The run invoked the namespaced `budhil-thijm-skills:grill-requirements`, wrote `docs/REQUIREMENTS.md` and matched the template.
