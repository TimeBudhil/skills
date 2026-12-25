# 07: Resume from a branch

**What to build:** update-jumppoint's last line includes the exact gather-jumppoint command for a new window. It names the branch when JUMPPOINT isn't on the default branch yet, with a note to commit first if JUMPPOINT is uncommitted there (D61). implement-phase's relay passes the phase branch, because its subagent works in a separate worktree. gather-jumppoint takes an optional branch and reads JUMPPOINT and the docs it links from it through git, with no checkout and no fetch. Its brief says it came from that branch and that the listed commands need it merged or checked out first. The new-window warning in CONVENTIONS and the README names the branch form (the reworded R2.10, whose row stays with phase 06). The dev flow's ending stays as it is (D40).

**Blocked by:** 05

**Covers:** R9.6, R10.3

**Status:** `🟡` in progress (branch `phase/07-tweak-takeaways-and-agent-models-t07`)

- [x] R9.6's criterion holds: the command names the branch on an unmerged branch and none on the default branch.
- [x] With JUMPPOINT uncommitted on its branch, the command comes with the note to commit first.
- [x] R10.3's criterion holds in a headless run: with JUMPPOINT only on an unpushed local branch, the brief comes from that branch, and the current branch and files are unchanged.
- [x] An unknown branch, or one with no JUMPPOINT, is reported by name and the run stops; a branch only on the remote is read from its last fetched copy.
- [x] The warning in CONVENTIONS and in the README both name the branch form.
- [x] All the pack's unit and static tests pass.
