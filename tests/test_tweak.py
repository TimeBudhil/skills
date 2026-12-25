"""Phase 07: tweak on its own branch (R23, D56, D68). skills/tweak/scripts/tweak_git.py run
as the skill runs it, then static checks that the skill's rules are written (not that
Claude follows them).

Run: python3 -m unittest tests/test_tweak.py
"""
import os
import re
import shutil
import shlex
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
        tip = self.git("rev-parse", "tweak/x")
        self.script("accept", "x", tip)  # run from the main checkout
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
        self.script("accept", "y", self.git("rev-parse", "HEAD", cwd=wt), cwd=inside)
        self.assertEqual(self.text("m.txt", cwd=inside), "m\n")


class Flow(Repo):
    """diff, ready, (docs), accept: the commands as the skill runs them."""

    def shown(self, name):
        return self.field(self.script("diff", name), "commit")

    def ready(self, name, *args, code=0):
        out = self.script("ready", name, self.shown(name), *args, code=code)
        return self.field(out, "ready") if code == 0 else out

    def accept(self, name, commit=None, *args, code=0):
        return self.script("accept", name, commit or self.ready(name), *args, code=code)

    def tweak_wt(self, name):
        return os.path.join(self.dir, ".worktrees", "tweak-" + name)

    def refused(self, name, command, *words, commit=None, args=()):
        """Refused: nothing of the user's changed, and the branch and worktree are as they were."""
        commit = commit or self.shown(name)
        wt = self.tweak_wt(name)
        before, tip = self.state(), self.git("rev-parse", "refs/heads/tweak/" + name)
        loose = self.git("status", "--porcelain", "-uall", cwd=wt)
        err = self.script(command, name, commit, *args, code=2)
        for w in words:
            self.assertIn(w, err)
        self.assertEqual(self.state(), before)
        self.assertEqual(self.git("rev-parse", "refs/heads/tweak/" + name), tip)
        self.assertEqual(self.git("status", "--porcelain", "-uall", cwd=wt), loose)
        return err

    def cleaned_up(self, name):
        self.assertNotIn("tweak/" + name, self.branches())
        self.assertFalse(os.path.exists(self.tweak_wt(name)))
        self.assertNotIn("tweak", self.git("config", "--local", "--list"))

    def user_commits(self, rel="theirs.txt", text="t\n"):
        self.write(rel, text)
        self.git("add", "--", rel)
        self.git("commit", "-qm", "user commit")

    def add_docs(self, name, rel="docs/HISTORY.md", line="- row\n"):
        wt = self.tweak_wt(name)
        path = os.path.join(wt, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a") as f:
            f.write(line)
        self.commit("docs: tweak", cwd=wt)


class Rewritten(Flow):
    """The user's branch dropped something the tweak carries: a merge would bring it back."""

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
        else:
            self.user_commits("later.txt")
            self.git("rebase", "-q", "--onto", "HEAD~2", "HEAD~1")

    def assert_rewritten(self, name):
        diff = self.script("diff", name)
        self.assertRegex(diff, r"(?m)^rewritten: .*main.*rewritten")
        for command in ("ready", "accept"):
            err = self.refused(name, command, "rewritten", "nothing was changed", "redo", "reject")
            self.assertIn("by hand", err)
        self.assertFalse(os.path.exists(os.path.join(self.dir, "secret.cfg")))

    def test_amend_reset_and_rebase(self):
        for how in ("amend", "reset", "rebase"):
            with self.subTest(how=how):
                self.setUp()
                name = self.prepare()
                self.assertNotIn("rewritten:", self.script("diff", name))
                self.rewrite(how)
                self.assert_rewritten(name)
                changed = re.findall(r"^changed: (.*)$", self.script("diff", name), re.M)
                self.assertEqual(changed, ["app.py"])

    def test_a_commit_the_branch_merged_or_was_rebased_onto_then_dropped(self):
        for how in ("merge", "rebase"):
            with self.subTest(how=how):
                self.setUp()
                name, wt = self.tweak()
                self.user_commits("secret.cfg")
                self.git(how, "-q", "main", cwd=wt)
                self.user_commits("more.txt")  # so the dropped commit was not the last tip
                self.git("reset", "-q", "--hard", "HEAD~2")
                self.assert_rewritten(name)

    def test_merging_some_other_branch_is_not_a_rewrite(self):
        name, wt = self.tweak()
        self.git("checkout", "-q", "-b", "side")
        self.user_commits("side.txt")
        self.git("checkout", "-q", "main")
        self.git("merge", "-q", "--no-edit", "side", cwd=wt)
        self.assertNotIn("rewritten:", self.script("diff", name))
        self.assertIn("changed: side.txt", self.script("diff", name))


class Help(Repo):
    def test_help_describes_every_command(self):
        out = self.script("--help")
        for line in ("ready <slug> <commit> [--docs]", "accept <slug> <commit>", "reject <slug>", "keep <slug>"):
            self.assertIn(line, out)


class Names(Flow):
    """A tag with a branch's name never stands in for the branch."""

    def test_tags_named_like_the_users_branch_and_the_tweak(self):
        old = self.git("rev-parse", "HEAD")
        self.user_commits()
        name, wt = self.tweak()
        self.git("tag", "main", old)
        self.git("tag", "tweak/" + name, old)
        out = self.script("diff", name)
        self.assertNotIn("rewritten:", out)
        self.assertEqual(re.findall(r"^changed: (.*)$", out, re.M), ["app.py"])
        self.assertIn(f"tweak/{name} into main", self.script("list"))
        self.assertIn("fast-forward", self.accept(name))
        self.assertEqual(self.text("app.py"), "tweaked\n")


class Ignored(Flow):
    """Ignored files in the tweak's worktree go with it, so the new ones are asked about."""

    def test_whole_ignored_folders_are_one_line(self):
        self.write(".gitignore", "*.env\n*.pyc\n")
        self.commit("ignores")
        name, wt = self.tweak()
        for rel in ("__pycache__/a.pyc", "__pycache__/b.pyc", "local.env"):
            self.write(rel, "SECRET\n", cwd=wt)
        out = self.script("diff", name)
        self.assertEqual(re.findall(r"^worktree ignored: (.*)$", out, re.M), ["__pycache__/", "local.env"])
        self.assertNotIn("SECRET", out)

    def test_accept_and_reject_want_the_new_ones_named(self):
        for command in ("accept", "reject"):
            with self.subTest(command=command):
                self.setUp()
                name, wt = self.tweak()
                commit = self.ready(name)
                self.write("build/out.env", "SECRET\n", cwd=wt)
                args = (name, commit) if command == "accept" else (name,)
                err = self.script(command, *args, code=2)
                self.assertIn("build/", err)
                self.assertIn("--discard", err)
                self.assertTrue(os.path.isdir(wt))
                out = self.script(command, *args, "--discard", "build/")
                self.assertIn("deleting ignored: build/", out)
                self.assertFalse(os.path.exists(wt))

    def test_what_start_brought_is_not_asked_about(self):
        hook = os.path.join(self.dir, ".git", "hooks", "post-checkout")
        with open(hook, "w") as f:
            f.write("#!/bin/sh\necho from-hook > hook.env\n")
        os.chmod(hook, 0o755)
        name, wt = self.tweak()
        self.assertIn("deleting ignored: hook.env", self.script("reject", name))


class FromInsideTheWorktree(Flow):
    def test_reject_prints_the_commit_and_finishes(self):
        name, wt = self.tweak()
        tip = self.git("rev-parse", "tweak/" + name)
        out = self.script("reject", name, cwd=wt)
        self.assertEqual(self.field(out, "commit"), tip)
        self.assertEqual(self.branches(), ["main"])
        self.assertFalse(os.path.exists(wt))

    def test_accept_finishes(self):
        name, wt = self.tweak()
        out = self.script("accept", name, self.ready(name), cwd=wt)
        self.assertIn("removed:", out)
        self.assertEqual(self.branches(), ["main"])
        self.assertEqual(self.text("app.py"), "tweaked\n")


class Diff(Flow):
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
        self.assertEqual(self.field(out, "command"), f"git diff --no-relative --ignore-submodules=none {base} {tip}")
        self.assertIn("docs written: no", out)

    def test_leaves_out_commits_the_target_gained(self):
        name, wt = self.tweak()
        self.user_commits()
        self.git("merge", "-q", "--no-edit", "main", cwd=wt)
        out = self.script("diff", "tweak/" + name)
        self.assertEqual(re.findall(r"^changed: (.*)$", out, re.M), ["app.py"])

    def test_diff_relative_from_a_subfolder_hides_nothing(self):
        self.write("sub/a.txt", "a\n")
        self.commit("sub")
        name, _ = self.tweak({"app.py": "tweaked\n", "sub/a.txt": "b\n"})
        self.git("config", "diff.relative", "true")
        out = self.script("diff", name, cwd=os.path.join(self.dir, "sub"))
        self.assertEqual(re.findall(r"^changed: (.*)$", out, re.M), ["app.py", "sub/a.txt"])
        self.assertIn("+tweaked", out)

    def test_a_submodule_set_to_ignore_all_is_still_shown(self):
        head = self.git("rev-parse", "HEAD")
        self.write(".gitmodules", '[submodule "lib"]\n\tpath = lib\n\turl = ./lib\n\tignore = all\n')
        self.git("add", ".gitmodules")
        self.git("update-index", "--add", "--cacheinfo", f"160000,{head},lib")
        self.git("commit", "-qm", "submodule")
        name, wt = self.tweak()
        self.git("update-index", "--add", "--cacheinfo", f"160000,{self.git('rev-parse', 'HEAD')},lib", cwd=wt)
        self.git("commit", "-qm", "move lib", cwd=wt)
        out = self.script("diff", name)
        self.assertIn("changed: lib", out)
        self.assertIn("Subproject commit", out)

    def test_names_commits_that_carry_claude_marks_and_rewrites_none(self):
        name, wt = self.tweak()
        self.git("commit", "--amend", "-qm",
                 "tweak\n\nCo-Authored-By: Claude <noreply@anthropic.com>", cwd=wt)
        tip = self.git("rev-parse", "HEAD", cwd=wt)
        self.assertIn(f"claude marks: {tip[:10]}", self.script("diff", name))
        self.refused(name, "accept", "Claude", tip[:10], commit=tip)

    def test_list_names_the_tweaks_still_open(self):
        self.assertEqual(self.script("list").strip(), "none")
        name, wt = self.tweak()
        self.git("branch", "tweak/mine")  # not made by tweak
        out = self.script("list")
        self.assertEqual(out.strip(), f"tweak/{name} into main worktree {wt}")


class Docs(Flow):
    def test_the_project_folder_it_was_run_from(self):
        self.write("packages/app/docs/REQUIREMENTS.md", "r\n")
        self.write("packages/app/src/x.py", "x\n")
        self.commit("monorepo")
        for where in ("packages/app", "packages/app/src"):
            with self.subTest(where=where):
                _, wt, out = self.start("x", cwd=os.path.join(self.dir, where))
                self.assertEqual(self.field(out, "docs"), os.path.join(wt, "packages", "app", "docs"))
        name, wt, out = self.start("y")
        self.assertEqual(self.field(out, "docs"), os.path.join(wt, "docs"))

    def test_a_branch_that_already_wrote_docs_says_so(self):
        name, _ = self.tweak()
        self.add_docs(name)
        tip = self.git("rev-parse", "--short=10", "tweak/" + name)
        self.assertIn(f"docs written: {tip}", self.script("diff", name))
        self.assertIn(f"docs written: {tip}", self.script("ready", name, self.shown(name)))

    def test_two_tweaks_that_each_append_history_both_go_in(self):
        self.user_commits("docs/HISTORY.md", "# History\n")
        one, _ = self.tweak({"one.txt": "1\n"}, slug="one")
        two, _ = self.tweak({"two.txt": "2\n"}, slug="two")
        for name in (one, two):
            commit = self.ready(name, "--docs")
            self.add_docs(name, line=f"- {name}\n")
            self.accept(name, commit)
        self.assertEqual(self.text("docs/HISTORY.md"), "# History\n- one\n- two\n")
        self.assertEqual(self.branches(), ["main"])


class SmallFixes(Flow):
    def late(self, name, rel):
        self.write(rel, "late\n", cwd=self.tweak_wt(name))
        self.commit("late", cwd=self.tweak_wt(name))

    def test_code_after_the_commit_shown_goes_back_to_the_user(self):
        name, _ = self.tweak()
        commit = self.ready(name)
        self.late(name, "late.txt")
        self.refused(name, "accept", "show the user", "ask again", commit=commit)

    def test_only_the_packs_files_under_docs_are_tweaks_own(self):
        for i, rel in enumerate(("docs/evil.js", "docs/guide/REQUIREMENTS.md", "docs/phases.js")):
            with self.subTest(rel=rel):
                name, _ = self.tweak(slug=f"s{i}")
                commit = self.ready(name)
                self.late(name, rel)
                self.assertIn("docs written: no", self.script("diff", name))
                self.refused(name, "accept", rel, commit=commit)

    def test_each_pack_file_may_follow_the_commit_shown(self):
        name, _ = self.tweak()
        commit = self.ready(name)
        for rel in ("REQUIREMENTS.md", "HISTORY.md", "GLOSSARY.md", "PLAN.md", "phases/01-a/phase.md"):
            self.add_docs(name, "docs/" + rel)
        self.assertNotIn("docs written: no", self.script("diff", name))
        self.accept(name, commit)

    def test_printed_command_brings_back_a_deleted_worktree(self):
        name, wt = self.tweak()
        commit = self.shown(name)
        shutil.rmtree(wt)
        err = self.script("accept", name, commit, code=2)
        command = re.search(r"git worktree add .*$", err, re.M).group(0)
        subprocess.run(shlex.split(command), cwd=self.dir, check=True, capture_output=True)
        self.accept(name, commit)

    def test_expired_reflog_still_sees_a_dropped_commit_the_tweak_took_in(self):
        for how in ("ready", "hand"):
            with self.subTest(how=how):
                self.setUp()
                name, wt = self.tweak()
                self.user_commits("secret.cfg")
                if how == "ready":
                    self.ready(name)
                else:
                    self.git("merge", "-q", "--no-edit", "main", cwd=wt)
                    self.shown(name)  # diff after a conflict is resolved by hand
                self.git("reset", "-q", "--hard", "HEAD~1")
                self.git("reflog", "expire", "--expire=all", "--all")
                self.assertRegex(self.script("diff", name), r"(?m)^rewritten: ")
                self.refused(name, "ready", "rewritten")

    def test_a_submodule_moved_after_the_commit_shown(self):
        head = self.git("rev-parse", "HEAD")
        self.write(".gitmodules", '[submodule "lib"]\n\tpath = lib\n\turl = ./lib\n\tignore = all\n')
        self.git("add", ".gitmodules")
        self.git("update-index", "--add", "--cacheinfo", f"160000,{head},lib")
        self.git("commit", "-qm", "submodule")
        os.mkdir(os.path.join(self.dir, "lib"))  # as a checkout leaves it, so status is clean
        name, wt = self.tweak()
        commit = self.ready(name)
        self.git("update-index", "--add", "--cacheinfo", f"160000,{self.git('rev-parse', 'HEAD')},lib", cwd=wt)
        self.git("commit", "-qm", "move lib", cwd=wt)
        self.refused(name, "accept", "change more than", "lib", commit=commit)

    def test_a_user_who_is_called_claude_can_accept(self):
        self.git("config", "user.name", "Claude Martin")
        self.git("config", "user.email", "claude@example.invalid")
        name, _ = self.tweak()
        self.assertNotIn("claude marks:", self.script("diff", name))
        self.accept(name)

    def test_claude_as_author_is_still_a_mark(self):
        name, wt = self.tweak()
        self.git("commit", "--amend", "-qm", "tweak", "--author", "Claude <noreply@anthropic.com>", cwd=wt)
        self.assertIn("claude marks:", self.script("diff", name))

    def test_a_whitespace_only_difference_counts(self):
        lines = [f"l{i}" for i in range(12)]
        self.write("code.py", "\n".join(lines) + "\n")
        self.commit("code")
        name, _ = self.tweak({"code.py": "\n".join([*lines[:9], "tweaked", *lines[10:]]) + "\n"})
        shown = self.shown(name)
        self.user_commits("code.py", "\n".join([*lines[:7], "    l7", *lines[8:]]) + "\n")
        self.assertEqual(self.field(self.script("ready", name, shown), "differs"), "yes")

    def test_after_a_merge_stops_partway_the_retry_says_what_happened(self):
        self.write(".gitattributes", "*.bin filter=x\n")
        self.write("a.bin", "a\n")
        self.commit("bin")
        name, _ = self.tweak({"a.bin": "b\n"})
        commit = self.shown(name)
        for key, value in (("smudge", "false"), ("clean", "cat"), ("required", "true")):
            self.git("config", "filter.x." + key, value)
        self.script("accept", name, commit, code=2)
        for command in ("ready", "accept"):
            err = self.script(command, name, commit, code=2)
            self.assertRegex(err, r"(?i)stopped partway[^\n]*a\.bin")
            self.assertRegex(err, r"(?i)don't commit")
            self.assertNotIn("Commit or move them", err)
        self.git("config", "filter.x.smudge", "cat")
        self.git("restore", "--source=HEAD", "--staged", "--worktree", "--", "a.bin")
        self.write("a.bin", "mine\n")  # a later edit of the user's is theirs
        self.assertNotIn("stopped partway", self.script("ready", name, commit, code=2))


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


class Ready(Flow):
    def test_nothing_new_leaves_everything_as_it_was(self):
        name, _ = self.tweak()
        before, tip = self.state(), self.shown(name)
        out = self.script("ready", name, tip)
        self.assertEqual(self.field(out, "ready"), tip)
        self.assertEqual(self.field(out, "new commits"), "none")
        self.assertEqual(self.state(), before)

    def test_merges_new_commits_into_the_tweak_not_the_checkout(self):
        name, wt = self.tweak()
        shown = self.shown(name)
        self.user_commits()
        self.write("notes.txt", "mine\n")
        before = self.state()
        out = self.script("ready", name, shown)
        self.assertEqual(self.state(), before)
        self.assertIn("1 merged from main", self.field(out, "new commits"))
        self.assertEqual(self.field(out, "differs"), "no")
        self.assertEqual(self.field(out, "ready"), self.git("rev-parse", "tweak/" + name))
        self.assertEqual(self.text("theirs.txt", cwd=wt), "t\n")

    def test_says_when_what_was_shown_now_differs(self):
        name, _ = self.tweak({"app.py": "one\n" + "keep\n" * 10 + "tweaked\n"})
        shown = self.shown(name)
        self.user_commits("app.py", "theirs\n" + "keep\n" * 10 + "tweaked\n")
        self.assertEqual(self.field(self.script("ready", name, shown), "differs"), "yes")

    def test_a_commit_added_after_diff_is_refused(self):
        name, wt = self.tweak()
        shown = self.shown(name)
        self.write("unseen.txt", "u\n", cwd=wt)
        self.commit("after the diff", cwd=wt)
        for command in ("ready", "accept"):
            self.refused(name, command, "diff", commit=shown)

    def test_refuses_a_conflict_and_names_the_files(self):
        self.user_commits("docs/HISTORY.md", "h\n")
        name, _ = self.tweak()
        self.add_docs(name)
        self.user_commits("docs/HISTORY.md", "theirs\n")
        err = self.refused(name, "ready", "conflict", "docs/HISTORY.md")
        self.assertRegex(err, r"(?i)docs/.*keeping both")

    def test_refuses_a_switched_branch(self):
        name, _ = self.tweak()
        self.git("checkout", "-q", "-b", "elsewhere")
        self.refused(name, "ready", "elsewhere", "main")
        self.git("checkout", "-q", "--detach")
        self.refused(name, "ready", "detached")

    def test_refuses_to_touch_an_uncommitted_file_before_any_merge(self):
        for stage in (False, True):
            with self.subTest(staged=stage):
                name, _ = self.tweak(slug=f"s{stage}")
                self.user_commits(f"other{stage}.txt")
                self.write("app.py", "mine\n")
                if stage:
                    self.git("add", "app.py")
                self.refused(name, "ready", "app.py", "discard")
                self.git("reset", "-q", "--hard")

    def test_refuses_over_uncommitted_docs_when_docs_will_be_written(self):
        self.user_commits("docs/REQUIREMENTS.md", "r\n")
        name, _ = self.tweak()
        self.write("docs/REQUIREMENTS.md", "mine\n")
        self.refused(name, "ready", "docs/REQUIREMENTS.md", args=("--docs",))
        self.ready(name)

    def test_refuses_to_overwrite_an_untracked_or_ignored_file(self):
        name, wt = self.tweak({"new.txt": "n\n"})
        self.write("new.txt", "mine\n")
        self.refused(name, "ready", "new.txt")
        os.remove(os.path.join(self.dir, "new.txt"))
        self.write("local.env", "theirs\n", cwd=wt)
        self.git("add", "-f", "local.env", cwd=wt)
        self.git("commit", "-qm", "env", cwd=wt)
        self.write("local.env", "SECRET\n")
        self.assertNotIn("SECRET", self.refused(name, "ready", "local.env"))

    def test_refuses_when_a_folder_it_needs_is_the_users_file(self):
        name, _ = self.tweak({"d/x.txt": "x\n"})
        self.write("d", "mine\n")
        self.refused(name, "ready", "d")

    def test_refuses_a_file_hidden_from_status(self):
        name, _ = self.tweak()
        self.git("update-index", "--assume-unchanged", "app.py")
        self.write("app.py", "mine\n")
        self.refused(name, "ready", "app.py")

    def test_refuses_while_the_worktree_has_uncommitted_changes(self):
        name, wt = self.tweak()
        self.write("loose.txt", "x\n", cwd=wt)
        self.refused(name, "ready", "loose.txt")

    def test_refuses_with_nothing_committed(self):
        name, _, _ = self.start()
        self.refused(name, "ready", "nothing")

    def test_a_merge_a_hook_rejects_is_undone(self):
        name, wt = self.tweak()
        self.user_commits()
        hook = os.path.join(self.dir, ".git", "hooks", "commit-msg")
        with open(hook, "w") as f:
            f.write("#!/bin/sh\necho no-thanks >&2\nexit 1\n")
        os.chmod(hook, 0o755)
        self.refused(name, "ready", "no-thanks")
        self.assertEqual(self.git("rev-parse", "-q", "--verify", "MERGE_HEAD", cwd=wt, ok=False), "")

    def test_only_a_branch_tweak_made(self):
        self.git("branch", "tweak/mine")
        tip = self.git("rev-parse", "HEAD")
        for command in ("ready", "accept"):
            self.assertIn("not made by tweak", self.script(command, "mine", tip, code=2))
        self.assertIn("tweak/mine", self.branches())


class Accept(Flow):
    def test_fast_forwards_keeps_unrelated_edits_and_cleans_up(self):
        name, _ = self.tweak()
        commit = self.ready(name)
        self.write("notes.txt", "mine\n")
        self.write("staged.txt", "s\n")
        self.git("add", "staged.txt")
        self.write("untracked.txt", "u\n")
        self.git("config", "merge.autostash", "true")
        status = self.git("status", "--porcelain", "-uall")
        out = self.accept(name, commit)
        self.assertIn("fast-forward", out)
        self.assertEqual(self.git("rev-parse", "HEAD"), commit)
        self.assertEqual(self.text("notes.txt"), "mine\n")
        self.assertEqual(self.git("status", "--porcelain", "-uall"), status)
        self.assertEqual(self.git("stash", "list"), "")
        self.cleaned_up(name)

    def test_refuses_when_the_users_branch_moved_again(self):
        name, _ = self.tweak()
        commit = self.ready(name)
        self.user_commits()
        self.refused(name, "accept", "ready", commit=commit)

    def test_only_docs_may_follow_the_commit_shown(self):
        name, wt = self.tweak()
        commit = self.ready(name)
        self.add_docs(name)
        self.write("late.txt", "l\n", cwd=wt)
        self.commit("late code", cwd=wt)
        self.refused(name, "accept", "late.txt", commit=commit)
        self.git("rm", "-q", "late.txt", cwd=wt)
        self.git("commit", "-qm", "and gone again", cwd=wt)
        self.refused(name, "accept", "late.txt", commit=commit)

    def test_refuses_to_touch_uncommitted_docs_then_goes_in_once(self):
        self.user_commits("docs/HISTORY.md", "h\n")
        name, _ = self.tweak()
        commit = self.ready(name)
        self.add_docs(name)
        self.write("docs/HISTORY.md", "h\nmine\n")
        self.refused(name, "accept", "docs/HISTORY.md", commit=commit)
        self.git("checkout", "-q", "docs/HISTORY.md")
        self.accept(name, commit)
        self.assertEqual(self.text("docs/HISTORY.md"), "h\n- row\n")

    def test_says_what_git_left_changed_when_a_merge_stops_partway(self):
        """A required filter that fails midway: no false `nothing was changed`."""
        self.write(".gitattributes", "*.bin filter=x\n")
        self.write("a.bin", "a\n")
        self.commit("bin")
        name, _ = self.tweak({"a.bin": "b\n"})
        commit = self.shown(name)
        for key, value in (("smudge", "false"), ("clean", "cat"), ("required", "true")):
            self.git("config", "filter.x." + key, value)
        err = self.script("accept", name, commit, code=2)
        self.assertIn("left these changed", err)
        self.assertIn("a.bin", err)
        self.assertNotIn("nothing was changed", err)
        self.assertIn("tweak/" + name, self.branches())

    def test_an_initialised_submodule_does_not_leave_the_branch_behind(self):
        lib = os.path.join(self.tmp, "lib")
        subprocess.run(["git", "init", "-q", "-b", "main", lib], check=True)
        self.identity(lib)
        self.user_commits_in(lib)
        self.git("-c", "protocol.file.allow=always", "submodule", "add", "-q", lib, "lib")
        self.commit("add submodule")
        for command in ("accept", "reject"):
            with self.subTest(command=command):
                name, wt = self.tweak({f"{command}.txt": "x\n"}, slug=command)
                self.git("-c", "protocol.file.allow=always", "submodule", "update", "--init", "-q", cwd=wt)
                out = self.accept(name) if command == "accept" else self.script("reject", name)
                self.assertNotIn("left:", out)
                self.cleaned_up(name)

    def user_commits_in(self, where):
        self.write("l.txt", "l\n", cwd=where)
        self.commit("lib", cwd=where)

    def test_says_what_is_left_and_how_to_remove_it(self):
        name, wt = self.tweak()
        commit = self.ready(name)
        self.git("worktree", "lock", wt)
        out = self.accept(name, commit)
        self.assertRegex(out, r"(?m)^left: .*git worktree remove")
        self.assertEqual(self.text("app.py"), "tweaked\n")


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
                     r"(?i)don't read them beyond"):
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

    def test_the_scripts_lines_are_shown_not_restated(self):
        self.assertRegex(self.text, r"`refused:`, `left:` and `error:`[^\n]*show them")
        self.assertRegex(self.text, r"(?i)never do the script's job by hand")

    def test_checks_the_branch_itself(self):
        """D74."""
        check = step(self.text, "Check and summarize")
        self.assertRegex(check, r"(?i)missing[^\n]*same agent")
        self.assertRegex(check, r"(?i)against the request")
        self.assertRegex(check, r"(?i)against the requirements[^\n]*grep the rows")
        self.assertRegex(check, r"(?i)needs to work isn't extra")

    def test_drafted_wording_and_blast_radius(self):
        check = step(self.text, "Check and summarize")
        self.assertRegex(check, r"skills/amend/SKILL\.md` § Showing drafted wording[^\n]*label")
        self.assertRegex(check, r"amend\.py\S* --docs <docs> [^\n]*--dry-run")
        preview = re.search(r"^python3 [^\n]*propagate\.py[^\n]*$", check, re.M).group(0)
        self.assertNotIn("--flag", preview)
        self.assertRegex(check, r"(?i)about 200 lines[^\n]*git diff")

    def test_the_writer_may_edit_docs_only_to_resolve_a_conflict(self):
        build = step(self.text, "Build")
        self.assertRegex(build, r"REQUIREMENTS, HISTORY, GLOSSARY, PLAN[^\n]*`phases/`[^\n]*edit none of them, except to resolve a merge conflict")
        self.assertRegex(build, r"(?i)anything else under `docs/` is code")

    def test_no_path_doubles_the_docs_folder(self):
        self.assertNotRegex(self.text, r"(docs/[^`\s]*` in `<docs>`|<docs>/docs)")

    def test_names_every_doc_accepting_will_change(self):
        check = step(self.text, "Check and summarize")
        self.assertRegex(check, r"(?i)every doc that accepting will change[^\n]*REQUIREMENTS[^\n]*GLOSSARY[^\n]*phase doc[^\n]*task file[^\n]*PLAN")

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
        self.assertRegex(check, r"`rewritten:`[^\n]*rewritten since the tweak started[^\n]*choices the line gives")
        self.assertRegex(step(self.text, "The final say"), r"(?i)`rewritten:`[^\n]*no accept")
        self.assertRegex(self.text, r"(?m)^- \*\*A kept tweak:\*\*[^\n]*`rewritten:`")

    def test_names_ignored_files_before_they_go(self):
        self.assertRegex(step(self.text, "Check and summarize"), r"`worktree ignored:`[^\n]*delete")

    def test_accept_readies_then_writes_docs_once_then_fast_forwards(self):
        """R23.4, D57, D64."""
        end = step(self.text, "Accept, keep or reject")
        order = [end.index(x) for x in ("`ready <slug> <commit>`", "update_status.py", "`accept <slug> <commit>`")]
        self.assertEqual(order, sorted(order))
        self.assertRegex(end, r"(?i)rerun the tests[^\n]*fail or[^\n]*`differs: yes`[^\n]*step 3")
        self.assertRegex(end, r"`docs written:`[^\n]*never add a row twice")
        self.assertIn("budhilthijm-skills:amend", end)
        self.assertIn("§ When tweak runs amend", end)
        self.assertRegex(end, r"update_status\.py\S* --docs <docs> --row")
        self.assertRegex(end, r"`✅`[^\n]*acceptance[^\n]*ran[^\n]*passed[^\n]*`🔵`")
        self.assertRegex(end, r"(?i)no `REQUIREMENTS\.md` in `<docs>`[^\n]*write none")
        self.assertRegex(end, r"reject <slug>")
        self.assertRegex(end, r"--discard")
        self.assertRegex(end, r"recover:")

    def test_a_pick_up_reruns_the_tests(self):
        self.assertRegex(self.text, r"(?m)^- \*\*A kept tweak:\*\*[^\n]*rerun the tests")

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
