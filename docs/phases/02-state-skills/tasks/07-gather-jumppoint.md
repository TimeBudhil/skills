# 07: gather-jumppoint and the fresh-window test

**What to build:** gather-jumppoint reads JUMPPOINT, then only the linked phase doc, its task status lines and the R rows they name (by grep), and gives a short brief: phase, frontier tasks, blocked tasks, open questions, the suggested next command. It writes nothing.

**Blocked by:** 05

**Covers:** R10.1

**Status:** `✅` verified (branch `p02-t05-07`)

- [x] In a fresh window on a copy of this repo, the brief names the next phase, its open tasks and their R-ids
- [x] The transcript shows only JUMPPOINT and the files it links being read
- [x] No file changes after a run

_Checked by `python3 tests/check-gather-jumppoint.py <project> <transcript.jsonl>` on a headless `claude -p --output-format stream-json` run of `/budhil-thijm-skills:gather-jumppoint` in a scratch copy of docs/ (phase 01 archived, JUMPPOINT from update-jumppoint): the brief named phase 02, all six open tasks and their R-ids; it read only JUMPPOINT and the 02 phase doc whole, grepped task lines and R rows; git status clean after._
