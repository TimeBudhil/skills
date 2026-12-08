"""The attribution check script (phase 06 task 09: R22.1, R22.3, N6.5), tested at its
seam: run the script on a fixture repo with a bare local remote and check only the
branch, the remote and what it prints.

Run: python3 -m unittest tests/test_check_attribution.py
"""
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "implement-phase", "scripts", "check_attribution.py")

USER = ("Ada Lovelace", "ada@example.com")
CLAUDE = ("Claude", "noreply@anthropic.com")
TRAILER = "Co-Authored-By: Claude <noreply@anthropic.com>"
GENERATED = "🤖 Generated with [Claude Code](https://claude.com/claude-code)"


def git(cwd, *args, env=None):
    r = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True, env=env)
    if r.returncode:
        raise RuntimeError(r.stderr)
    return r.stdout.strip()


def run(cwd, *args):
    return subprocess.run([sys.executable, SCRIPT, *args], cwd=cwd,
                          capture_output=True, text=True)


def history(repo, rev="HEAD"):
    """One dict per commit, oldest first: hash, tree, author, committer, message."""
    out = git(repo, "log", "--reverse", "--format=%H%x1f%T%x1f%an <%ae>%x1f%cn <%ce>%x1f%B%x1e", rev)
    rows = []
    for rec in out.split("\x1e"):
        rec = rec.strip("\n")
        if not rec:
            continue
        h, t, a, c, msg = rec.split("\x1f")
        rows.append({"hash": h, "tree": t, "author": a, "committer": c, "message": msg.strip()})
    return rows


class Fixture(unittest.TestCase):
    """A repo whose `work` branch tracks a bare remote. pushed: plain, then one flagged
    commit (trailer). unpushed: one commit per attribution case, then a plain one."""

    push_flagged = True

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.remote = os.path.join(self.tmp.name, "remote.git")
        self.repo = os.path.join(self.tmp.name, "repo")
        subprocess.run(["git", "init", "-q", "--bare", self.remote], check=True)
        subprocess.run(["git", "init", "-q", "-b", "work", self.repo], check=True)
        git(self.repo, "config", "user.name", USER[0])
        git(self.repo, "config", "user.email", USER[1])
        git(self.repo, "config", "commit.gpgsign", "false")
        git(self.repo, "remote", "add", "origin", self.remote)
        self.planted = {}
        self.commit("plain pushed", "a.txt")
        if self.push_flagged:
            self.planted["pushed trailer"] = self.commit("pushed with trailer", "b.txt",
                                                         body=TRAILER)
        git(self.repo, "push", "-q", "-u", "origin", "work")
        self.pushed_tip = git(self.repo, "rev-parse", "HEAD")
        self.planted["author"] = self.commit("claude author", "c.txt", author=CLAUDE)
        self.planted["committer"] = self.commit("claude committer", "d.txt", committer=CLAUDE)
        self.planted["trailer"] = self.commit("unpushed trailer", "e.txt",
                                              body="Keeps this line.\n\n" + TRAILER)
        self.planted["generated"] = self.commit("generated line", "f.txt",
                                                body=GENERATED + "\n\n" + TRAILER)
        self.commit("plain unpushed", "g.txt", body="Mentions Claude in prose only.")
        self.before = history(self.repo)

    def tearDown(self):
        self.tmp.cleanup()

    def commit(self, subject, path, body="", author=None, committer=None):
        with open(os.path.join(self.repo, path), "w") as f:
            f.write(subject + "\n")
        git(self.repo, "add", path)
        env = dict(os.environ)
        if author:
            env.update(GIT_AUTHOR_NAME=author[0], GIT_AUTHOR_EMAIL=author[1])
        if committer:
            env.update(GIT_COMMITTER_NAME=committer[0], GIT_COMMITTER_EMAIL=committer[1])
        msg = subject + ("\n\n" + body if body else "")
        git(self.repo, "commit", "-q", "-m", msg, env=env)
        return git(self.repo, "rev-parse", "HEAD")

    @staticmethod
    def flagged(row):
        text = " ".join([row["author"], row["committer"], row["message"]])
        return bool(re.search(r"claude <|anthropic|co-authored-by: claude|generated with",
                              text, re.I))


class Flags(Fixture):
    def test_flags_exactly_the_planted_commits(self):
        r = run(self.repo)
        printed = set(re.findall(r"\b[0-9a-f]{40}\b", r.stdout))
        old_hashes = {row["hash"] for row in self.before}
        self.assertEqual(printed & old_hashes, set(self.planted.values()), r.stdout)

    def test_each_case_is_named_with_its_reason(self):
        out = run(self.repo).stdout
        for kind, h in self.planted.items():
            line = next(l for l in out.splitlines() if h in l)
            want = {"pushed trailer": "trailer", "author": "author", "committer": "committer",
                    "trailer": "trailer", "generated": "generated"}[kind]
            self.assertIn(want, line)


class Cleans(Fixture):
    def test_no_unpushed_commit_is_flagged_after_a_run(self):
        run(self.repo)
        after = history(self.repo)
        unpushed = after[len(after) - 5:]
        self.assertEqual([r for r in unpushed if self.flagged(r)], [])

    def test_contents_change_only_in_attribution(self):
        run(self.repo)
        after = history(self.repo)
        self.assertEqual([r["tree"] for r in after], [r["tree"] for r in self.before])
        new = {r["tree"]: r for r in after}
        old = {r["tree"]: r for r in self.before}
        user = f"{USER[0]} <{USER[1]}>"
        self.assertEqual(new[old_tree(old, self.planted["author"])]["author"], user)
        self.assertEqual(new[old_tree(old, self.planted["committer"])]["committer"], user)
        self.assertEqual(new[old_tree(old, self.planted["trailer"])]["message"],
                         "unpushed trailer\n\nKeeps this line.")
        self.assertEqual(new[old_tree(old, self.planted["generated"])]["message"],
                         "generated line")
        plain = self.before[-1]
        self.assertEqual(new[plain["tree"]]["message"], plain["message"])
        self.assertEqual(new[plain["tree"]]["author"], plain["author"])

    def test_a_second_run_changes_nothing(self):
        run(self.repo)
        tip = git(self.repo, "rev-parse", "HEAD")
        run(self.repo)
        self.assertEqual(git(self.repo, "rev-parse", "HEAD"), tip)

    def test_worktree_stays_clean(self):
        run(self.repo)
        self.assertEqual(git(self.repo, "status", "--porcelain"), "")


class Pushed(Fixture):
    def test_pushed_flagged_commit_is_listed_and_unchanged(self):
        r = run(self.repo)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        line = next(l for l in r.stdout.splitlines() if self.planted["pushed trailer"] in l)
        self.assertIn("pushed", line)
        self.assertEqual(git(self.repo, "rev-parse", "HEAD~5"), self.pushed_tip)
        self.assertEqual(git(self.remote, "rev-parse", "work"), self.pushed_tip)
        self.assertIn(self.planted["pushed trailer"],
                      git(self.repo, "rev-list", "HEAD").split())


class CleanExit(Fixture):
    push_flagged = False

    def test_exit_zero_when_only_unpushed_commits_were_flagged(self):
        r = run(self.repo)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(run(self.repo).returncode, 0)


class Base(Fixture):
    def test_base_limits_the_scan(self):
        r = run(self.repo, "--base", self.pushed_tip)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn(self.planted["pushed trailer"], r.stdout)


class Errors(unittest.TestCase):
    def test_outside_a_repo_is_an_error(self):
        with tempfile.TemporaryDirectory() as d:
            r = run(d)
            self.assertEqual(r.returncode, 1)
            self.assertTrue(r.stderr)


def old_tree(old_by_tree, commit_hash):
    return next(t for t, r in old_by_tree.items() if r["hash"] == commit_hash)


if __name__ == "__main__":
    unittest.main()
