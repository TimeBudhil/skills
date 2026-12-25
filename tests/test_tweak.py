"""Phase 07: tweak on its own branch (R23, D56, D68). skills/tweak/scripts/tweak_git.py run
as the skill runs it, then static checks that the skill's rules are written (not that
Claude follows them).

Run: python3 -m unittest tests/test_tweak.py
"""
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "tweak", "SKILL.md")
SCRIPT = os.path.join(ROOT, "skills", "tweak", "scripts", "tweak_git.py")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


class Repo(unittest.TestCase):
    """A repo on main with two committed files."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = os.path.realpath(tmp.name)
        self.dir = os.path.join(self.tmp, "repo")
        os.mkdir(self.dir)
        self.git("init", "-q", "-b", "main")
        self.identity(self.dir)
        self.write("app.py", "one\n" + "keep\n" * 10 + "last\n")
        self.write("notes.txt", "notes\n")
        self.write(".gitignore", "*.env\n")
        self.commit("base")

    def identity(self, where):
        for key, value in (("user.email", "t@example.invalid"), ("user.name", "t"),
                           ("commit.gpgsign", "false")):
            self.git("config", key, value, cwd=where)

    def git(self, *args, cwd=None, ok=True):
        r = subprocess.run(["git", "-C", cwd or self.dir, *args], capture_output=True, text=True)
        if ok:
            self.assertEqual(r.returncode, 0, f"git {args}: {r.stderr}")
        return r.stdout.strip()

    def write(self, rel, text, cwd=None):
        path = os.path.join(cwd or self.dir, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def text(self, rel, cwd=None):
        return read(os.path.join(cwd or self.dir, rel))

    def commit(self, subject, cwd=None):
        self.git("add", "-A", cwd=cwd)
        self.git("commit", "-qm", subject, cwd=cwd)

    def script(self, *args, cwd=None, code=0):
        r = subprocess.run([sys.executable, SCRIPT, *args], cwd=cwd or self.dir,
                           capture_output=True, text=True,
                           env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout if code == 0 else r.stderr

    def field(self, out, name):
        return re.search(rf"^{name}: (.*)$", out, re.M).group(1)

    def start(self, slug="add x", cwd=None):
        out = self.script("start", slug, cwd=cwd)
        return self.field(out, "tweak"), self.field(out, "worktree"), out

    def tweak(self, files=None, slug="add x"):
        """A started tweak with one commit: (slug, worktree)."""
        name, wt, _ = self.start(slug)
        for rel, text in (files or {"app.py": "tweaked\n"}).items():
            self.write(rel, text, cwd=wt)
        self.commit("tweak: change", cwd=wt)
        return name, wt

    def state(self):
        """Everything of the user's that a refusal or a reject must leave as it was."""
        files = {}
        for base, dirs, names in os.walk(self.dir):
            dirs[:] = [d for d in dirs if d not in (".git", ".worktrees")]
            for n in names:
                p = os.path.join(base, n)
                with open(p, "rb") as f:
                    files[os.path.relpath(p, self.dir)] = f.read()
        return (self.git("rev-parse", "HEAD"), self.git("symbolic-ref", "HEAD", ok=False),
                self.git("status", "--porcelain", "-uall"), self.git("diff", "--cached"),
                self.git("stash", "list"), files)

    def branches(self):
        return self.git("for-each-ref", "--format=%(refname:short)", "refs/heads").split()


class Start(Repo):
    def test_branch_and_worktree_from_head_without_touching_the_checkout(self):
        head = self.git("rev-parse", "HEAD")
        self.write("notes.txt", "mine\n")
        self.write("new file.txt", "mine\n")
        before = self.state()
        name, wt, out = self.start("Add the X, please!")
        self.assertEqual(name, "add-the-x-please")
        self.assertEqual(wt, os.path.join(self.dir, ".worktrees", "tweak-add-the-x-please"))
        self.assertEqual(self.field(out, "branch"), "tweak/add-the-x-please")
        self.assertEqual(self.field(out, "into"), "main")
        self.assertEqual(self.field(out, "base"), head)
        self.assertEqual(re.findall(r"^uncommitted: (.*)$", out, re.M), ["new file.txt", "notes.txt"])
        self.assertEqual(self.git("rev-parse", "HEAD", cwd=wt), head)
        self.assertEqual(self.text("notes.txt", cwd=wt), "notes\n")
        self.assertEqual(self.state(), before)  # .worktrees/ stays out of git status

    def test_a_slug_in_use_gets_a_number(self):
        self.assertEqual(self.start("x")[0], "x")
        self.assertEqual(self.start("x")[0], "x-2")
        self.git("branch", "tweak/x-3")
        os.mkdir(os.path.join(self.dir, ".worktrees", "tweak-x-4"))
        self.assertEqual(self.start("x")[0], "x-5")

    def test_detached_head_is_refused(self):
        self.git("checkout", "-q", "--detach")
        self.assertIn("detached", self.script("start", "x", code=2))
        self.assertEqual(self.branches(), ["main"])

    def test_a_repo_with_no_commits_is_refused(self):
        empty = os.path.join(self.tmp, "empty")
        subprocess.run(["git", "init", "-q", empty], check=True)
        self.assertIn("no commits", self.script("start", "x", cwd=empty, code=2))
        self.assertFalse(os.path.exists(os.path.join(empty, ".worktrees")))

    def test_outside_a_repo_is_refused(self):
        plain = os.path.join(self.tmp, "plain")
        os.mkdir(plain)
        self.assertIn("not a git repository", self.script("start", "x", cwd=plain, code=2))
        self.assertEqual(os.listdir(plain), [])

    def test_a_failed_checkout_leaves_no_branch_or_worktree(self):
        self.write(".gitattributes", "*.bin filter=x\n")
        self.write("a.bin", "a\n")
        self.commit("bin")
        for key, value in (("smudge", "false"), ("clean", "cat"), ("required", "true")):
            self.git("config", "filter.x." + key, value)
        before = self.state()
        self.script("start", "x", code=1)
        self.assertEqual(self.state(), before)
        self.assertEqual(self.branches(), ["main"])
        self.assertFalse(os.path.exists(os.path.join(self.dir, ".worktrees", "tweak-x")))

    def test_a_branch_named_tweak_is_named_as_what_is_in_the_way(self):
        self.git("branch", "tweak")
        before = self.state()
        err = self.script("start", "x", code=2)
        self.assertRegex(err, r"branch named `tweak`")
        self.assertIn("git branch -m tweak", err)
        self.assertEqual(self.state(), before)
        self.assertFalse(os.path.exists(os.path.join(self.dir, ".worktrees", "tweak-x")))

    def test_from_a_subfolder(self):
        self.write("sub/a.txt", "a\n")
        self.commit("sub")
        _, wt, _ = self.start("x", cwd=os.path.join(self.dir, "sub"))
        self.assertEqual(wt, os.path.join(self.dir, ".worktrees", "tweak-x"))

    def test_from_inside_another_worktree_branches_from_it_and_merges_back_there(self):
        other = os.path.join(self.tmp, "other")
        self.git("worktree", "add", "-q", "-b", "feature", other)
        self.write("f.txt", "f\n", cwd=other)
        self.commit("feature work", cwd=other)
        _, wt, out = self.start("x", cwd=other)
        self.assertEqual(wt, os.path.join(self.dir, ".worktrees", "tweak-x"))
        self.assertEqual(self.field(out, "into"), "feature")
        self.write("g.txt", "g\n", cwd=wt)
        self.commit("tweak", cwd=wt)
        main = self.git("rev-parse", "main")
        self.script("accept", "x")  # run from the main checkout
        self.assertEqual(self.text("g.txt", cwd=other), "g\n")
        self.assertEqual(self.git("rev-parse", "main"), main)

    def test_says_what_submodules_are_not_covered(self):
        lib = os.path.join(self.tmp, "lib")
        subprocess.run(["git", "init", "-q", "-b", "main", lib], check=True)
        self.identity(lib)
        self.write("l.txt", "l\n", cwd=lib)
        self.commit("lib", cwd=lib)
        self.git("-c", "protocol.file.allow=always", "submodule", "add", "-q", lib, "lib")
        self.commit("add submodule")
        _, _, out = self.start("x")
        self.assertRegex(out, r"note: .*submodule.*not covered")
        inside = os.path.join(self.dir, "lib")
        self.identity(inside)
        _, wt, out = self.start("y", cwd=inside)
        self.assertEqual(wt, os.path.join(inside, ".worktrees", "tweak-y"))
        self.assertRegex(out, r"note: .*submodule.*not covered")
        self.write("m.txt", "m\n", cwd=wt)
        self.commit("tweak", cwd=wt)
        self.script("accept", "y", cwd=inside)
        self.assertEqual(self.text("m.txt", cwd=inside), "m\n")


class Rewritten(Repo):
    """The user's branch dropped the tweak's starting commit: a merge would bring it back."""

    def prepare(self):
        self.write("secret.cfg", "key\n")
        self.write("code.py", "c\n")
        self.commit("add code and a secret")
        return self.tweak()[0]

    def rewrite(self, how):
        if how == "amend":
            self.git("rm", "-q", "secret.cfg")
            self.git("commit", "-q", "--amend", "-m", "without the secret")
        elif how == "reset":
            self.git("reset", "-q", "--hard", "HEAD~1")
        else:  # rebase the secret's commit away, keeping a later one
            self.write("later.txt", "l\n")
            self.commit("later")
            self.git("rebase", "-q", "--onto", "HEAD~2", "HEAD~1")

    def test_accept_refuses_and_diff_says_so_first(self):
        for how in ("amend", "reset", "rebase"):
            with self.subTest(how=how):
                self.setUp()
                name = self.prepare()
                self.assertNotIn("rewritten:", self.script("diff", name))
                self.rewrite(how)
                diff = self.script("diff", name)
                self.assertRegex(diff, r"(?m)^rewritten: .*main.*rewritten")
                self.assertEqual(re.findall(r"^changed: (.*)$", diff, re.M), ["app.py"])
                before, tip = self.state(), self.git("rev-parse", "tweak/" + name)
                err = self.script("accept", name, code=2)
                self.assertIn("rewritten", err)
                self.assertIn("nothing was changed", err)
                self.assertEqual(self.state(), before)
                self.assertEqual(self.git("rev-parse", "tweak/" + name), tip)
                self.assertFalse(os.path.exists(os.path.join(self.dir, "secret.cfg")))

    def test_a_later_commit_the_branch_merged_and_the_user_then_dropped(self):
        name, wt = self.tweak()
        self.write("secret.cfg", "key\n")
        self.commit("secret")
        self.git("merge", "-q", "--no-edit", "main", cwd=wt)
        self.git("reset", "-q", "--hard", "HEAD~1")
        self.assertIn("rewritten:", self.script("diff", name))
        self.assertIn("rewritten", self.script("accept", name, code=2))
        self.assertFalse(os.path.exists(os.path.join(self.dir, "secret.cfg")))


class Ignored(Repo):
    """Ignored files in the tweak's worktree go with it, so they are named."""

    def test_accept_and_diff_name_them(self):
        name, wt = self.tweak()
        self.write("local.env", "SECRET\n", cwd=wt)
        diff = self.script("diff", name)
        self.assertIn("worktree ignored: local.env", diff)
        out = self.script("accept", name)
        self.assertIn("deleting ignored: local.env", out)
        self.assertNotIn("SECRET", out + diff)

    def test_reject_refuses_new_ones_until_the_user_was_told(self):
        name, wt = self.tweak()
        self.write("sub/local.env", "SECRET\n", cwd=wt)
        err = self.script("reject", name, code=2)
        self.assertIn("sub/local.env", err)
        self.assertNotIn("SECRET", err)
        self.assertTrue(os.path.isdir(wt))
        out = self.script("reject", name, "--discard", "sub/local.env")
        self.assertIn("deleting ignored: sub/local.env", out)
        self.assertFalse(os.path.exists(wt))

    def test_reject_does_not_stop_for_caches_or_what_start_brought(self):
        self.write(".gitignore", "*.env\n__pycache__/\nnode_modules/\n*.pyc\n")
        self.commit("ignores")
        hook = os.path.join(self.dir, ".git", "hooks", "post-checkout")
        with open(hook, "w") as f:
            f.write("#!/bin/sh\necho from-hook > hook.env\n")
        os.chmod(hook, 0o755)
        name, wt = self.tweak()
        for rel in ("__pycache__/a.pyc", "node_modules/x/i.js", "b.pyc"):
            self.write(rel, "x\n", cwd=wt)
        out = self.script("reject", name)
        self.assertIn("deleting ignored: hook.env", out)
        self.assertIn("deleting ignored: node_modules/", out)


class FromInsideTheWorktree(Repo):
    def test_reject_prints_the_commit_and_finishes(self):
        name, wt = self.tweak()
        tip = self.git("rev-parse", "tweak/" + name)
        out = self.script("reject", name, cwd=wt)
        self.assertEqual(self.field(out, "commit"), tip)
        self.assertEqual(self.branches(), ["main"])
        self.assertFalse(os.path.exists(wt))

    def test_accept_finishes(self):
        name, wt = self.tweak()
        out = self.script("accept", name, cwd=wt)
        self.assertIn("removed:", out)
        self.assertEqual(self.branches(), ["main"])
        self.assertEqual(self.text("app.py"), "tweaked\n")


class Diff(Repo):
    def test_compares_the_branch_with_its_starting_commit(self):
        name, wt = self.tweak({"app.py": "tweaked\n", "added.txt": "new\n"})
        self.write("loose.txt", "x\n", cwd=wt)
        self.write("notes.txt", "mine\n")
        out = self.script("diff", name)
        self.assertEqual(re.findall(r"^changed: (.*)$", out, re.M), ["added.txt", "app.py"])
        self.assertIn("worktree uncommitted: loose.txt", out)
        self.assertIn("checkout uncommitted: notes.txt", out)
        self.assertIn("+tweaked", out)
        self.assertNotIn("+mine", out)
        base, tip = self.git("rev-parse", "main"), self.git("rev-parse", "tweak/" + name)
        self.assertEqual(self.field(out, "commit"), tip)
        self.assertEqual(self.field(out, "command"), f"git diff {base} {tip}")

    def test_leaves_out_commits_the_target_gained(self):
        name, wt = self.tweak()
        self.write("theirs.txt", "t\n")
        self.commit("user commit")
        self.git("merge", "-q", "--no-edit", "main", cwd=wt)
        out = self.script("diff", "tweak/" + name)
        self.assertEqual(re.findall(r"^changed: (.*)$", out, re.M), ["app.py"])

    def test_list_names_the_tweaks_still_open(self):
        self.assertEqual(self.script("list").strip(), "none")
        name, wt = self.tweak()
        self.git("branch", "tweak/mine")  # not made by tweak
        out = self.script("list")
        self.assertEqual(out.strip(), f"tweak/{name} into main worktree {wt}")


class Keep(Repo):
    def test_records_the_request_for_a_new_window(self):
        name, wt = self.tweak()
        before = self.state()
        out = self.script("keep", name, "clear all notes,\nso I can start over")
        self.assertIn(f"kept: tweak/{name}", out)
        self.assertIn(wt, out)
        self.assertEqual(self.state(), before)
        request = "request: clear all notes, so I can start over"
        self.assertIn(request, self.script("list").splitlines()[1].strip())
        self.assertIn(request, self.script("diff", name).splitlines())

    def test_only_a_branch_tweak_made(self):
        self.git("branch", "tweak/mine")
        self.assertIn("not made by tweak", self.script("keep", "mine", "x", code=2))


class Accept(Repo):
    def refused(self, name, *words):
        """Refused: nothing of the user's changed and the branch and worktree are kept."""
        before, tip = self.state(), self.git("rev-parse", "tweak/" + name)
        err = self.script("accept", name, code=2)
        for w in words:
            self.assertIn(w, err)
        self.assertEqual(self.state(), before)
        self.assertEqual(self.git("rev-parse", "tweak/" + name), tip)
        self.assertTrue(os.path.isdir(os.path.join(self.dir, ".worktrees", "tweak-" + name)))
        return err

    def cleaned_up(self, name):
        self.assertNotIn("tweak/" + name, self.branches())
        self.assertFalse(os.path.exists(os.path.join(self.dir, ".worktrees", "tweak-" + name)))
        self.assertNotIn("tweak", self.git("config", "--local", "--list"))

    def test_fast_forwards_keeps_unrelated_edits_and_cleans_up(self):
        name, _ = self.tweak()
        tip = self.git("rev-parse", "tweak/" + name)
        self.write("notes.txt", "mine\n")
        self.write("staged.txt", "s\n")
        self.git("add", "staged.txt")
        self.write("untracked.txt", "u\n")
        status = self.git("status", "--porcelain", "-uall")
        out = self.script("accept", name)
        self.assertIn("fast-forward", out)
        self.assertEqual(self.git("rev-parse", "HEAD"), tip)
        self.assertEqual(self.text("app.py"), "tweaked\n")
        self.assertEqual(self.text("notes.txt"), "mine\n")
        self.assertEqual(self.git("status", "--porcelain", "-uall"), status)
        self.cleaned_up(name)

    def test_merges_when_the_user_committed_meanwhile(self):
        name, _ = self.tweak()
        self.write("theirs.txt", "t\n")
        self.commit("user commit")
        self.write("notes.txt", "mine\n")
        self.git("config", "merge.ff", "only")
        self.git("config", "merge.autostash", "true")
        out = self.script("accept", name)
        self.assertIn("merge commit", out)
        self.assertEqual(len(self.git("log", "-1", "--format=%P").split()), 2)
        self.assertEqual(self.text("app.py"), "tweaked\n")
        self.assertEqual(self.text("notes.txt"), "mine\n")
        self.assertEqual(self.git("stash", "list"), "")
        self.cleaned_up(name)

    def test_strips_claude_marks_from_its_commits(self):
        name, wt = self.tweak()
        self.git("commit", "--amend", "-qm",
                 "tweak\n\nCo-Authored-By: Claude <noreply@anthropic.com>", cwd=wt)
        self.script("accept", name)
        self.assertEqual(self.git("log", "-1", "--format=%B"), "tweak")

    def test_refuses_when_the_user_switched_branch(self):
        name, _ = self.tweak()
        self.git("checkout", "-q", "-b", "elsewhere")
        self.refused(name, "elsewhere", "main")
        self.git("checkout", "-q", "--detach")
        self.refused(name, "detached")

    def test_refuses_a_conflict(self):
        name, _ = self.tweak()
        self.write("app.py", "theirs\n")
        self.commit("user commit")
        self.refused(name, "conflict", "app.py")

    def test_refuses_to_touch_an_uncommitted_file(self):
        for stage in (False, True):
            with self.subTest(staged=stage):
                name, _ = self.tweak(slug=f"s{stage}")
                self.write("app.py", "mine\n")
                if stage:
                    self.git("add", "app.py")
                self.refused(name, "app.py")
                self.git("reset", "-q", "--hard")

    def test_refuses_to_overwrite_an_untracked_or_ignored_file(self):
        name, wt = self.tweak({"new.txt": "n\n"})
        self.write("new.txt", "mine\n")
        self.refused(name, "new.txt")
        os.remove(os.path.join(self.dir, "new.txt"))
        self.write("local.env", "theirs\n", cwd=wt)
        self.git("add", "-f", "local.env", cwd=wt)
        self.git("commit", "-qm", "env", cwd=wt)
        self.write("local.env", "SECRET\n")
        self.assertNotIn("SECRET", self.refused(name, "local.env"))

    def test_refuses_when_a_folder_it_needs_is_the_users_file(self):
        name, _ = self.tweak({"d/x.txt": "x\n"})
        self.write("d", "mine\n")
        self.refused(name, "d")

    def test_refuses_a_file_hidden_from_status(self):
        name, _ = self.tweak()
        self.git("update-index", "--assume-unchanged", "app.py")
        self.write("app.py", "mine\n")
        self.refused(name, "app.py")

    def test_refuses_a_merge_commit_over_staged_changes(self):
        name, _ = self.tweak()
        self.write("theirs.txt", "t\n")
        self.commit("user commit")
        self.write("staged.txt", "s\n")
        self.git("add", "staged.txt")
        self.refused(name, "staged", "staged.txt")

    def test_refuses_while_the_worktree_has_uncommitted_changes(self):
        name, wt = self.tweak()
        self.write("loose.txt", "x\n", cwd=wt)
        self.refused(name, "loose.txt")

    def test_refuses_with_nothing_committed(self):
        name, _, _ = self.start()
        self.refused(name, "nothing")

    def test_a_merge_a_hook_rejects_is_undone(self):
        name, _ = self.tweak()
        self.write("theirs.txt", "t\n")
        self.commit("user commit")
        hook = os.path.join(self.dir, ".git", "hooks", "commit-msg")
        with open(hook, "w") as f:
            f.write("#!/bin/sh\necho no-thanks >&2\nexit 1\n")
        os.chmod(hook, 0o755)
        self.write("notes.txt", "mine\n")
        self.refused(name, "no-thanks")
        self.assertEqual(self.git("rev-parse", "-q", "--verify", "MERGE_HEAD", ok=False), "")

    def test_refuses_before_merging_when_a_git_filter_fails(self):
        """A required filter that fails midway would leave the file deleted."""
        self.write(".gitattributes", "*.bin filter=x\n")
        self.write("a.bin", "a\n")
        self.commit("bin")
        name, _ = self.tweak({"a.bin": "b\n"})
        for key, value in (("smudge", "false"), ("clean", "cat"), ("required", "true")):
            self.git("config", "filter.x." + key, value)
        self.refused(name, "filter", "a.bin")

    def test_says_what_git_left_changed_when_a_merge_stops_partway(self):
        """A filter that passes the check and fails in the merge: no false `nothing was changed`."""
        self.write(".gitattributes", "*.bin filter=x\n")
        self.write("a.bin", "a\n")
        self.commit("bin")
        name, _ = self.tweak({"a.bin": "b\n"})
        once = os.path.join(self.tmp, "once")
        for key, value in (("smudge", f"test ! -e '{once}' && touch '{once}' && cat"),
                           ("clean", "cat"), ("required", "true")):
            self.git("config", "filter.x." + key, value)
        err = self.script("accept", name, code=2)
        self.assertIn("left these changed", err)
        self.assertIn("a.bin", err)
        self.assertNotIn("nothing was changed", err)
        self.assertIn("tweak/" + name, self.branches())

    def test_only_a_branch_tweak_made(self):
        self.git("branch", "tweak/mine")
        self.assertIn("not made by tweak", self.script("accept", "mine", code=2))
        self.assertIn("tweak/mine", self.branches())


class Reject(Repo):
    def test_removes_branch_and_worktree_and_prints_the_commit(self):
        name, wt = self.tweak()
        tip = self.git("rev-parse", "tweak/" + name)
        self.write("notes.txt", "mine\n")
        before = self.state()
        out = self.script("reject", name)
        self.assertEqual(self.field(out, "commit"), tip)
        self.assertEqual(self.state(), before)
        self.assertEqual(self.branches(), ["main"])
        self.assertFalse(os.path.exists(wt))
        self.git("branch", "back", tip)

    def test_refuses_uncommitted_changes_nobody_was_told_about(self):
        name, wt = self.tweak()
        self.write("app.py", "more\n", cwd=wt)
        self.write("loose.txt", "x\n", cwd=wt)
        err = self.script("reject", name, "--discard", "app.py", code=2)
        self.assertIn("loose.txt", err)
        self.assertEqual(self.text("app.py", cwd=wt), "more\n")
        self.assertIn("tweak/" + name, self.branches())
        self.script("reject", name, "--discard", "app.py", "loose.txt")
        self.assertFalse(os.path.exists(wt))

    def test_only_a_branch_and_worktree_tweak_made(self):
        other = os.path.join(self.dir, ".worktrees", "tweak-mine")
        self.git("worktree", "add", "-q", "-b", "tweak/mine", other)
        self.assertIn("not made by tweak", self.script("reject", "mine", code=2))
        self.assertTrue(os.path.isdir(other))
        self.assertIn("not made by tweak", self.script("reject", "main", code=2))

    def test_refuses_a_worktree_the_user_switched(self):
        name, wt = self.tweak()
        self.git("checkout", "-q", "-b", "mine", cwd=wt)
        self.assertIn("mine", self.script("reject", name, code=2))
        self.assertTrue(os.path.isdir(wt))
        self.assertIn("tweak/" + name, self.branches())

    def test_refuses_a_branch_checked_out_elsewhere(self):
        name, wt = self.tweak()
        self.git("worktree", "remove", wt)
        self.git("checkout", "-q", "tweak/" + name)
        self.script("reject", name, code=2)
        self.assertIn("tweak/" + name, self.branches())



def step(text, title):
    m = re.search(rf"^### \d+\. {title}\n(.*?)(?=^### |^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


class Skill(unittest.TestCase):
    def setUp(self):
        self.text = read(SKILL)

    def test_steps_in_order(self):
        self.assertEqual(re.findall(r"^### \d+\. (.*)$", self.text, re.M),
                         ["Start", "Build", "Check and summarize", "The final say", "Accept, keep or reject"])

    def test_frontmatter(self):
        self.assertTrue(self.text.startswith("---\nname: tweak\n"))
        self.assertRegex(self.text, r"(?m)^description: .*branch")

    def test_asks_before_coding_only_in_four_cases(self):
        start = step(self.text, "Start")
        self.assertRegex(start, r"(?i)only in these four cases")
        for case in (r"read more than one way", r"clearly too big", r"conflict", r"uncommitted changes"):
            self.assertRegex(start, rf"(?im)^- [^\n]*{case}")
        self.assertRegex(start, r"(?i)go ahead from the last commit[^\n]*commit them first")
        self.assertRegex(start, r"(?i)no conflict means no question")
        self.assertRegex(start, r"grep -nE")
        self.assertIn('start "', start)

    def test_one_agent_writes_on_the_writer_model_in_the_worktree(self):
        """R23.5, D63."""
        build = step(self.text, "Build")
        self.assertRegex(build, r"Start one agent[^\n]*`tweak's writer`[^\n]*§ Agent models[^\n]*passing the model")
        brief = re.search(r"^> .*$", build, re.M).group(0)
        for rule in (r"(?i)work only there", r"(?i)commit", r"Co-Authored-By", r"`\.env`",
                     r"(?i)copy no ignored file and install nothing",
                     r"(?i)don't read anything under `docs/` beyond"):
            self.assertRegex(brief, rule)
        self.assertRegex(self.text, r"(?i)never edit the code yourself")
        self.assertRegex(build, r"(?i)without the user's yes")

    def test_the_exact_block(self):
        check = step(self.text, "Check and summarize")
        self.assertIn("Asked:        <the request in a few words>\nChanged:      <files>\n"
                      "Extra:        <what wasn't asked for, or none>\n"
                      "Requirements: <untouched | changed: IDs | new: capability or ID | conflicts with: IDs>", check)

    def test_nothing_comes_before_the_block(self):
        check = step(self.text, "Check and summarize")
        self.assertRegex(check, r"(?i)first line is `Asked:`[^\n]*no sentence[^\n]*before")

    def test_a_refused_accept_leaves_the_users_files_to_the_user(self):
        end = step(self.text, "Accept, keep or reject")
        self.assertRegex(end, r"(?i)theirs to do[^\n]*don't offer to[^\n]*never suggest discarding")

    def test_checks_the_branch_itself(self):
        """D74."""
        check = step(self.text, "Check and summarize")
        self.assertRegex(check, r"(?i)missing[^\n]*same agent")
        self.assertRegex(check, r"(?i)against the request")
        self.assertRegex(check, r"(?i)against the requirements[^\n]*grep the rows")
        self.assertRegex(check, r"(?i)needs to work isn't extra")

    def test_drafted_wording_and_blast_radius(self):
        check = step(self.text, "Check and summarize")
        self.assertRegex(check, r"(?m)^\s*AI-generated suggestion for <ID>:$")
        self.assertRegex(check, r"amend\.py\S* --docs <worktree>/docs [^\n]*--dry-run")
        preview = re.search(r"^python3 [^\n]*propagate\.py[^\n]*$", check, re.M).group(0)
        self.assertNotIn("--flag", preview)
        self.assertRegex(check, r"(?i)about 200 lines[^\n]*git diff")

    def test_final_say_every_time(self):
        say = step(self.text, "The final say")
        self.assertRegex(say, r"(?i)every time")
        self.assertIn("AskUserQuestion", say)
        for choice in ("accept", "adjust", "keep", "reject"):
            self.assertRegex(say, rf"(?m)^- \*\*{choice}")
        self.assertRegex(say, r"(?i)conflict[^\n]*accept means rewording")
        self.assertRegex(say, r"(?i)nothing reaches[^\n]*before[^\n]*accept")
        self.assertRegex(say, r"(?i)tests? fail")

    def test_a_kept_tweak_can_be_picked_up_in_a_new_window(self):
        self.assertRegex(self.text, r"(?m)^- \*\*A kept tweak:\*\*[^\n]*`list`[^\n]*`diff <slug>`[^\n]*`request:`")
        self.assertRegex(step(self.text, "Accept, keep or reject"), r"\*\*Keep\.\*\*[^\n]*`keep <slug> \"<[^\n]*why")

    def test_says_what_to_do_when_tests_fail_are_missing_or_the_change_grows(self):
        self.assertRegex(step(self.text, "Build"), r"(?i)\*\*Too big:\*\*[^\n]*ask[^\n]*reject")
        self.assertRegex(step(self.text, "Check and summarize"), r"(?i)that there are none")

    def test_a_rewritten_branch_is_told_before_the_final_say(self):
        check = step(self.text, "Check and summarize")
        self.assertRegex(check, r"`rewritten:`[^\n]*rewritten since the tweak started")
        self.assertRegex(check, r"(?i)redo[^\n]*new tweak[^\n]*only if they say so[^\n]*keep[^\n]*reject")
        self.assertRegex(step(self.text, "The final say"), r"(?i)`rewritten:`[^\n]*no accept")
        self.assertRegex(self.text, r"(?m)^- \*\*A kept tweak:\*\*[^\n]*`rewritten:`")

    def test_names_ignored_files_before_they_go(self):
        self.assertRegex(step(self.text, "Check and summarize"), r"`worktree ignored:`[^\n]*delete")

    def test_accept_writes_docs_in_the_worktree_then_merges(self):
        """R23.4, D57, D64."""
        end = step(self.text, "Accept, keep or reject")
        self.assertIn("budhilthijm-skills:amend", end)
        self.assertIn("§ When tweak runs amend", end)
        self.assertRegex(end, r"update_status\.py\S* --docs <worktree>/docs --row")
        self.assertRegex(end, r"`✅`[^\n]*acceptance[^\n]*ran[^\n]*passed[^\n]*`🔵`")
        self.assertLess(end.index("update_status.py"), end.index("accept <slug>"))
        self.assertRegex(end, r"(?i)no `docs/REQUIREMENTS\.md`[^\n]*no docs")
        self.assertRegex(end, r"reject <slug>")
        self.assertRegex(end, r"git branch")
        self.assertRegex(end, r"--discard")

    def test_never_pushes_offers_jumppoint_or_edits_the_checkout(self):
        self.assertRegex(self.text, r"(?i)never push")
        self.assertRegex(self.text, r"(?i)no JUMPPOINT offer")
        self.assertNotIn("--add-child", self.text)

    def test_the_old_machinery_is_gone(self):
        self.assertNotRegex(self.text, r"(?i)snapshot|\bundo <|--leave|tweak_diff|finished id")
        self.assertFalse(os.path.exists(os.path.join(os.path.dirname(SCRIPT), "tweak_diff.py")))

    def test_plugin_root_fallback(self):
        self.assertIn("If `${CLAUDE_PLUGIN_ROOT}` is empty, the plugin root is the folder "
                      "two levels above this SKILL.md.", self.text)


class AmendUnderTweak(unittest.TestCase):
    def setUp(self):
        text = read(os.path.join(ROOT, "skills", "amend", "SKILL.md"))
        m = re.search(r"^## When tweak runs amend\n(.*?)(?=^## |\Z)", text, re.M | re.S)
        self.section = m.group(1) if m else ""

    def test_works_in_the_tweak_worktree(self):
        self.assertRegex(self.section, r"(?i)tweak's worktree")

    def test_accept_already_approved_the_wording(self):
        self.assertRegex(self.section, r"(?i)accept[^\n]*approv[^\n]*don't ask again")

    def test_no_jumppoint_offer(self):
        self.assertRegex(self.section, r"(?i)skip step 11")

    def test_a_new_child_writes_no_stale_flags_and_is_not_placed_in_a_phase(self):
        self.assertRegex(self.section, r"(?i)new child row or capability[^\n]*skip steps 6[^\n]*8")
        self.assertRegex(self.section, r"(?i)no stale flag")

    def test_a_reword_is_still_flagged(self):
        self.assertRegex(self.section, r"(?i)reword[^\n]*step 6[^\n]*flag")

    def test_conventions_names_the_exception(self):
        text = read(os.path.join(ROOT, "templates", "CONVENTIONS.md"))
        offer = text.split("## Offer protocol", 1)[1].split("\n## ", 1)[0]
        self.assertRegex(offer, r"\*\*tweak's exception\*\*[^\n]*amend[^\n]*no offer")


class LabelElsewhere(unittest.TestCase):
    """D72: a breakdown, a mapping and the rest carry the label."""

    def test_skills_that_show_claudes_drafts(self):
        for name, pattern in (("to-tasks", r"breakdown under the line `AI-generated suggestion:`"),
                              ("restructure", r"mapping under the line `AI-generated suggestion:`"),
                              ("to-plan", r"The AI-generated suggestion in step 2"),
                              ("update-jumppoint", r"rules for the AI-generated suggestions"),
                              ("tweak", r"smaller first step[^\n]*`AI-generated suggestion:`")):
            with self.subTest(skill=name):
                self.assertRegex(read(os.path.join(ROOT, "skills", name, "SKILL.md")), pattern)

    def test_amends_description_names_the_new_capability(self):
        text = read(os.path.join(ROOT, "skills", "amend", "SKILL.md"))
        self.assertRegex(text, r"(?m)^description:.*add a new capability")

    def test_amend_prints_the_label_wherever_it_shows_a_draft(self):
        text = read(os.path.join(ROOT, "skills", "amend", "SKILL.md"))
        shown = text.split("## Showing drafted wording\n", 1)[1].split("\n## ", 1)[0]
        self.assertRegex(shown, r"(?m)^AI-generated suggestion for <ID>:$")
        self.assertIn("§ AI-generated suggestions", shown)
        self.assertEqual(text.count("as in § Showing drafted wording"), 3)


class ReadmeRow(unittest.TestCase):
    def test_row_is_built(self):
        row = re.search(r"^\| `tweak` \|.*\| `✅` \|$", read(os.path.join(ROOT, "README.md")), re.M)
        self.assertIsNotNone(row)
        self.assertRegex(row.group(0), r"branch")


if __name__ == "__main__":
    unittest.main()
