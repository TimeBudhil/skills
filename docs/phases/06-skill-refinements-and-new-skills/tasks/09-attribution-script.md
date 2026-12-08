# 09: Attribution check script

**What to build:** A script in the pack flags commits on a branch whose author or committer is Claude/Anthropic, or whose message has a `Co-Authored-By: Claude` trailer or a "Generated with Claude Code" line. For unpushed flagged commits it drops the trailer and line and resets author and committer to the user's git identity; flagged commits already on the remote are only listed. It runs by hand with a one-line command documented in README.

**Blocked by:** None (can start immediately)

**Covers:** R22.1, R22.3, N6.5

**Status:** `🟡` in progress (branch `phase/06-skill-refinements-and-new-skills-t09`)

- [x] R22.1's criterion holds: on a fixture with one commit of each kind, exactly the planted commits are flagged (unit)
- [x] R22.3's criterion holds: after a run, no unpushed commit is flagged and commit contents are unchanged apart from attribution (unit)
- [x] N6.5's criterion holds: pushed flagged commits are listed and their hashes unchanged (unit)
- [x] README documents the command
