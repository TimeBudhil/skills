# 06: README, NOTICE and portability check

**What to build:** The README shows the main flow, one row per skill (purpose, reads, writes) and one row per doc, and recommends grill-me as an optional external companion. A NOTICE section and the license file credit Matt Pocock (MIT). A grep confirms the pack has no personal names, paths or emails.

**Blocked by:** 04, 05

**Covers:** R1.2, R1.3, R1.5, N3.1

**Status:** `🔵` built, not verified (branch `p01-t06`)

- [x] README has the flow diagram, a row for every planned skill and every doc, and a 'Recommended with' line for grill-me
- [x] NOTICE and license credit Matt Pocock under MIT
- [ ] Grepping the pack for the author's name and home path finds nothing

_Unverified:_ the grep (`bash tests/check-readme-notice.sh`) finds no home paths, emails or other name uses, but the plugin/repo name `budhil-thijm-skills` (D1) contains the author's name, in `.claude-plugin/*.json` and `README.md`. D1 and N3.1 conflict; the user has to decide. The mermaid diagram wasn't checked in a renderer.
