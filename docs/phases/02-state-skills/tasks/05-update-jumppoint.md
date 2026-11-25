# 05: update-jumppoint

**What to build:** update-jumppoint rewrites JUMPPOINT from the template: read/update rules generated from the conventions file, the doc index, the next phase with links to its phase doc and R-ids, and the open questions that block it. It runs by hand too.

**Blocked by:** None (can start immediately)

**Covers:** R9.1, R9.3, N1.1

**Status:** `✅` verified (branch `p02-t05-07`)

- [x] On a copy of this repo, the output has all four sections and every link resolves
- [x] The file is within 100 lines
- [x] `/update-jumppoint` works on its own

_Checked by `python3 tests/check-jumppoint.py <docs>` after a headless `/budhil-thijm-skills:update-jumppoint` run on a scratch copy of this repo's docs/ (JUMPPOINT removed first): 52 lines; headings, links, Next phase and rules pass; only JUMPPOINT.md changed. Running it in a subagent (N1.4) is task 06._
