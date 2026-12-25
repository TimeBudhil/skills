"""Phase 07 task 06: tweak's code change (R23.1, R23.2, R23.3, R23.5, D55, D56, D63,
D68, D69). The script that keeps the tweak's own diff apart from what was already
uncommitted, run as the skill runs it, then static checks that the skill's rules are
written (not that Claude follows them).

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
SCRIPT = os.path.join(ROOT, "skills", "tweak", "scripts", "tweak_diff.py")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


class Repo(unittest.TestCase):
    """A repo with two committed files."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@example.invalid")
        self.git("config", "user.name", "t")
        self.write("app.py", "one\n" + "keep\n" * 10 + "last\n")
        self.write("notes.txt", "notes\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "base")

    def git(self, *args):
        return subprocess.run(["git", "-C", self.dir, *args], check=True,
                              capture_output=True, text=True).stdout

    def write(self, rel, text):
        with open(os.path.join(self.dir, rel), "w", encoding="utf-8") as f:
            f.write(text)

    def text(self, rel):
        return read(os.path.join(self.dir, rel))

    def run_script(self, *args):
        return subprocess.run([sys.executable, SCRIPT, *args], cwd=self.dir,
                              capture_output=True, text=True)

    def snapshot(self):
        r = self.run_script("snapshot")
        self.assertEqual(r.returncode, 0, r.stderr)
        first, *rest = r.stdout.splitlines()
        self.assertTrue(first.startswith("snapshot: "), first)
        return first.split()[1], rest

    def path(self, rel):
        return os.path.join(self.dir, rel)

    def diff(self, since):
        """(finished id, the rest of the output) as the skill reads them."""
        r = self.run_script("diff", since)
        self.assertEqual(r.returncode, 0, r.stderr)
        first, rest = r.stdout.split("\n", 1)
        self.assertTrue(first.startswith("finished: "), first)
        return first.split()[1], rest

    def undo(self, since, finished, *args, code=0):
        before = self.state()
        r = self.run_script("undo", since, finished, *args)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        self.assertEqual(r.stderr, "")
        self.assertEqual(self.state(), before)
        return r.stdout.splitlines()

    def state(self):
        """What a run must leave as it was: HEAD, the branch, the stash list and the index."""
        return (self.git("rev-parse", "HEAD"), self.git("branch"), self.git("stash", "list"),
                self.git("diff", "--cached"))


class Snapshot(Repo):
    def test_clean_tree_lists_nothing(self):
        self.assertEqual(self.snapshot()[1], [])

    def test_lists_modified_staged_and_untracked_files(self):
        self.write("notes.txt", "mine\n")
        self.write("staged file.txt", "s\n")
        self.git("add", "staged file.txt")
        self.write("new.txt", "n\n")
        before = self.state()
        self.assertEqual(sorted(self.snapshot()[1]),
                         ["uncommitted: new.txt", "uncommitted: notes.txt",
                          "uncommitted: staged file.txt"])
        self.assertEqual(self.state(), before)

    def test_outside_a_repo_is_an_error(self):
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([sys.executable, SCRIPT, "snapshot"], cwd=d,
                               capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("git repository", r.stderr)


class Diff(Repo):
    """R23.3, D68: only the tweak's own changes."""

    def test_leaves_out_what_was_already_uncommitted(self):
        self.write("notes.txt", "mine\n")
        self.write("scratch.txt", "mine too\n")
        tree, _ = self.snapshot()
        self.write("app.py", self.text("app.py").replace("last", "tweaked"))
        self.write("test_new.py", "added by the tweak\n")
        before = self.state()
        out = self.diff(tree)[1]
        self.assertEqual([l for l in out.splitlines() if l.startswith("changed: ")],
                         ["changed: app.py", "changed: test_new.py"])
        self.assertIn("+tweaked", out)
        self.assertIn("+added by the tweak", out)
        self.assertNotIn("mine", out)
        self.assertEqual(self.state(), before)

    def test_in_an_already_changed_file_shows_only_the_new_hunk(self):
        self.write("app.py", self.text("app.py").replace("one", "users own edit"))
        tree, _ = self.snapshot()
        self.write("app.py", self.text("app.py").replace("last", "tweaked"))
        out = self.diff(tree)[1]
        self.assertIn("+tweaked", out)
        self.assertNotIn("+users own edit", out)

    def test_nothing_changed(self):
        tree, _ = self.snapshot()
        self.assertEqual(self.diff(tree)[1], "no changes\n")


class Undo(Repo):
    """R23.2, D69: taking the tweak's edits back never loses the user's own."""

    def test_restores_the_tree_as_snapshotted(self):
        self.write("app.py", self.text("app.py").replace("one", "users own edit"))
        self.write("scratch.txt", "mine\n")
        mine = self.text("app.py")
        tree, _ = self.snapshot()
        self.write("app.py", "rewritten\n")
        self.write("scratch.txt", "rewritten\n")
        self.write("test_new.py", "new\n")
        os.remove(os.path.join(self.dir, "notes.txt"))
        self.undo(tree, self.diff(tree)[0])
        self.assertEqual(self.text("app.py"), mine)
        self.assertEqual(self.text("scratch.txt"), "mine\n")
        self.assertEqual(self.text("notes.txt"), "notes\n")
        self.assertFalse(os.path.exists(self.path("test_new.py")))

    def test_restores_staged_and_deleted_files_from_a_subfolder(self):
        self.write("notes.txt", "staged by user\n")
        self.git("add", "notes.txt")
        os.remove(self.path("app.py"))
        os.mkdir(self.path("sub"))
        tree, _ = self.snapshot()
        self.write("notes.txt", "tweaked\n")
        self.write("app.py", "brought back by the tweak\n")
        self.write("sub/made.py", "new\n")
        finished = self.diff(tree)[0]
        before = self.state()
        r = subprocess.run([sys.executable, SCRIPT, "undo", tree, finished],
                           cwd=self.path("sub"), capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.text("notes.txt"), "staged by user\n")
        self.assertFalse(os.path.exists(self.path("app.py")))
        self.assertFalse(os.path.exists(self.path("sub/made.py")))
        self.assertEqual(self.state(), before)


class IgnoredFiles(Repo):
    """A file that was there before the tweak is never deleted, and an ignored
    file's contents are never printed, whatever the tweak does to the ignore rules."""

    def setUp(self):
        super().setUp()
        self.write(".gitignore", ".env\nnode_modules/\n*.log\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "ignore")
        self.write(".env", "SECRET=hunter2\n")
        for d in ("node_modules/pkg", "logs"):
            os.makedirs(self.path(d))
        self.write("node_modules/pkg/index.js", "dependency_code\n")
        self.write("logs/a.log", "log_line\n")

    def test_removing_the_ignore_rules_exposes_nothing(self):
        tree, rest = self.snapshot()
        self.assertEqual(rest, [])
        self.write(".gitignore", "")
        finished, out = self.diff(tree)
        for secret in ("hunter2", "dependency_code", "log_line"):
            self.assertNotIn(secret, out)
        self.assertIn("not shown: .env", out)
        self.undo(tree, finished)
        self.assertEqual(self.text(".env"), "SECRET=hunter2\n")
        self.assertEqual(self.text("node_modules/pkg/index.js"), "dependency_code\n")
        self.assertEqual(self.text("logs/a.log"), "log_line\n")
        self.assertIn(".env", self.text(".gitignore"))

    def test_a_new_file_beside_an_ignored_one_is_the_tweaks(self):
        """Only folders that are themselves ignored are protected whole."""
        tree, _ = self.snapshot()
        self.write("logs/made.py", "new\n")
        finished, out = self.diff(tree)
        self.assertIn("changed: logs/made.py", out)
        self.undo(tree, finished)
        self.assertFalse(os.path.exists(self.path("logs/made.py")))
        self.assertTrue(os.path.exists(self.path("logs/a.log")))

    def test_new_rule_over_the_users_untracked_file_leaves_it_alone(self):
        self.write("draft.txt", "users draft\n")
        tree, _ = self.snapshot()
        self.write(".gitignore", self.text(".gitignore") + "draft.txt\n")
        finished, out = self.diff(tree)
        self.assertNotIn("users draft", out)
        self.assertNotIn("changed: draft.txt", out)
        self.undo(tree, finished)
        self.assertEqual(self.text("draft.txt"), "users draft\n")

    def test_new_rule_over_an_untracked_file_the_tweak_edited_is_not_printed(self):
        self.write("draft.txt", "users draft\n")
        tree, _ = self.snapshot()
        self.write(".gitignore", self.text(".gitignore") + "draft.txt\n")
        self.write("draft.txt", "users draft\nadded\n")
        finished, out = self.diff(tree)
        self.assertNotIn("users draft", out)
        self.assertIn("not shown: draft.txt", out)
        self.undo(tree, finished)
        self.assertEqual(self.text("draft.txt"), "users draft\n")

    def test_new_rule_over_a_file_the_tweak_created_names_it(self):
        tree, _ = self.snapshot()
        self.write(".gitignore", self.text(".gitignore") + "made.txt\n")
        self.write("made.txt", "made_by_tweak\n")
        finished, out = self.diff(tree)
        self.assertNotIn("made_by_tweak", out)
        self.assertIn("not shown: made.txt", out)
        lines = self.undo(tree, finished, code=2)
        self.assertTrue(any(l.startswith("left: made.txt") for l in lines), lines)
        self.assertTrue(os.path.exists(self.path("made.txt")))
        self.assertNotIn("made.txt", self.text(".gitignore"))


class UndoWhatCannotBeRestored(Repo):
    """Leave it, name it, exit 2, and restore the rest."""

    def assertLeft(self, lines, path):
        self.assertTrue(any(l.startswith(f"left: {path} ") for l in lines), lines)

    def test_file_turned_into_a_folder_is_restored(self):
        tree, _ = self.snapshot()
        os.remove(self.path("notes.txt"))
        os.makedirs(self.path("notes.txt/deep"))
        self.write("notes.txt/deep/a.py", "a\n")
        self.undo(tree, self.diff(tree)[0])
        self.assertEqual(self.text("notes.txt"), "notes\n")

    def test_folder_turned_into_a_file_is_restored(self):
        os.mkdir(self.path("pkg"))
        self.write("pkg/a.py", "a\n")
        tree, _ = self.snapshot()
        os.remove(self.path("pkg/a.py"))
        os.rmdir(self.path("pkg"))
        self.write("pkg", "now a file\n")
        self.undo(tree, self.diff(tree)[0])
        self.assertEqual(self.text("pkg/a.py"), "a\n")

    def test_folder_holding_something_else_is_left(self):
        self.write(".git/info/exclude", "*.log\n")
        tree, _ = self.snapshot()
        os.remove(self.path("notes.txt"))
        os.mkdir(self.path("notes.txt"))
        self.write("notes.txt/a.py", "a\n")
        self.write("notes.txt/run.log", "kept\n")
        self.write("app.py", "tweaked\n")
        lines = self.undo(tree, self.diff(tree)[0], code=2)
        self.assertLeft(lines, "notes.txt")
        self.assertEqual(self.text("notes.txt/run.log"), "kept\n")
        self.assertTrue(self.text("app.py").startswith("one\n"))

    def nested_repo(self, rel, commit):
        os.makedirs(self.path(rel), exist_ok=True)
        self.git("init", "-q", rel)
        self.write(f"{rel}/inner.txt", "inner\n")
        if commit:
            self.git("-C", rel, "add", "-A")
            self.git("-C", rel, "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                     "commit", "-qm", "inner")

    def test_new_nested_repo_is_never_deleted(self):
        for commit in (True, False):
            with self.subTest(commit=commit):
                rel = f"vendor{int(commit)}"
                tree, _ = self.snapshot()
                self.nested_repo(rel, commit)
                self.write("app.py", "tweaked\n")
                finished, out = self.diff(tree)
                self.assertNotIn("inner", out)
                self.assertLeft(self.undo(tree, finished, code=2), f"{rel}/")
                self.assertEqual(self.text(f"{rel}/inner.txt"), "inner\n")
                self.assertTrue(self.text("app.py").startswith("one\n"))

    def test_file_turned_into_a_nested_repo_is_left(self):
        tree, _ = self.snapshot()
        os.remove(self.path("notes.txt"))
        self.nested_repo("notes.txt", True)
        lines = self.undo(tree, self.diff(tree)[0], code=2)
        self.assertLeft(lines, "notes.txt")
        self.assertEqual(self.text("notes.txt/inner.txt"), "inner\n")


class UndoKeepsLaterEdits(Repo):
    """Edits made after the agent finished are the user's."""

    def test_leaves_and_names_files_changed_since_the_agent_finished(self):
        tree, _ = self.snapshot()
        self.write("app.py", "tweaked\n")
        self.write("notes.txt", "tweaked\n")
        self.write("made.py", "made\n")
        finished = self.diff(tree)[0]
        self.write("app.py", "hand fix\n")
        self.write("made.py", "hand fix\n")
        self.write("mine.txt", "written meanwhile\n")
        lines = self.undo(tree, finished, code=2)
        self.assertEqual(self.text("app.py"), "hand fix\n")
        self.assertEqual(self.text("made.py"), "hand fix\n")
        self.assertEqual(self.text("mine.txt"), "written meanwhile\n")
        self.assertEqual(self.text("notes.txt"), "notes\n")
        for path in ("app.py", "made.py"):
            self.assertTrue(any(l.startswith(f"left: {path} ") for l in lines), lines)

    def test_diff_from_the_finished_id_shows_the_users_own_edits(self):
        tree, _ = self.snapshot()
        self.write("app.py", "tweaked\n")
        finished = self.diff(tree)[0]
        self.write("notes.txt", "hand fix\n")
        out = self.diff(finished)[1]
        self.assertIn("changed: notes.txt", out)
        self.assertNotIn("changed: app.py", out)

    def test_leave_names_a_file_the_user_fixed_before_the_agent_went_on(self):
        tree, _ = self.snapshot()
        self.write("app.py", "tweaked, with the users fix, tweaked again\n")
        finished = self.diff(tree)[0]
        self.undo(tree, finished, "--leave", "app.py", code=2)
        self.assertEqual(self.text("app.py"), "tweaked, with the users fix, tweaked again\n")


class LeavePaths(Repo):
    """A --leave path is normalised, and one that matches nothing is refused."""

    def setUp(self):
        super().setUp()
        os.mkdir(self.path("sub"))
        self.since, _ = self.snapshot()
        self.write("app.py", "tweaked, then fixed by hand\n")
        self.write("notes.txt", "tweaked\n")
        self.finished = self.diff(self.since)[0]

    def test_other_spellings_of_the_path_are_left(self):
        for spelling in ("./app.py", "sub/../app.py", os.path.realpath(self.path("app.py")),
                         self.path("app.py")):
            with self.subTest(spelling=spelling):
                self.write("notes.txt", "tweaked\n")
                lines = self.undo(self.since, self.finished, "--leave", spelling, code=2)
                self.assertEqual(self.text("app.py"), "tweaked, then fixed by hand\n", lines)
                self.assertEqual(self.text("notes.txt"), "notes\n")

    def test_dotted_path_is_relative_to_the_current_folder(self):
        r = subprocess.run([sys.executable, SCRIPT, "undo", self.since, self.finished,
                            "--leave", "../app.py"], cwd=self.path("sub"),
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(self.text("app.py"), "tweaked, then fixed by hand\n")

    def test_repeating_the_flag_leaves_each_file(self):
        self.undo(self.since, self.finished, "--leave", "app.py", "--leave", "notes.txt", code=2)
        self.assertEqual(self.text("app.py"), "tweaked, then fixed by hand\n")
        self.assertEqual(self.text("notes.txt"), "tweaked\n")

    def test_unknown_path_is_refused_with_nothing_changed(self):
        for args in (["ap.py"], ["app.py", "nope.py"], ["sub"], []):
            with self.subTest(args=args):
                r = self.run_script("undo", self.since, self.finished, "--leave", *args)
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertEqual(r.stdout, "")
                self.assertEqual(self.text("app.py"), "tweaked, then fixed by hand\n")
                self.assertEqual(self.text("notes.txt"), "tweaked\n")


class NewIgnoreRuleOverAFolderThatWasThere(Repo):
    """A folder already holding the user's untracked files is never called new."""

    def setUp(self):
        super().setUp()
        os.mkdir(self.path("scratch"))
        self.write("scratch/mine.txt", "users_own\n")

    def tweak(self, *made):
        since, _ = self.snapshot()
        self.write(".gitignore", "scratch/\n")
        for path in made:
            self.write(path, "made_by_tweak\n")
        finished, out = self.diff(since)
        return since, finished, out

    def test_nothing_new_inside_is_not_reported(self):
        since, finished, out = self.tweak()
        self.assertNotIn("new)", out)
        self.assertNotIn("not shown: scratch", out)
        lines = self.undo(since, finished)
        self.assertEqual(lines, ["removed: .gitignore"])
        self.assertEqual(self.text("scratch/mine.txt"), "users_own\n")

    def test_only_the_file_that_is_new_is_named(self):
        since, finished, out = self.tweak("scratch/made.txt")
        self.assertIn("not shown: scratch/made.txt (ignored, new)", out)
        self.assertNotIn("not shown: scratch/ ", out)
        self.assertNotIn("mine.txt", out)
        lines = self.undo(since, finished, code=2)
        self.assertEqual([l for l in lines if l.startswith("left: ")],
                         ["left: scratch/made.txt (new ignored file)"])

    def test_folder_that_held_only_an_ignored_file(self):
        self.write(".gitignore", "*.log\n")
        os.mkdir(self.path("logs"))
        self.write("logs/a.log", "log\n")
        since, _ = self.snapshot()
        self.write(".gitignore", "*.log\nlogs/\n")
        self.write("logs/made.txt", "made\n")
        finished, out = self.diff(since)
        self.assertIn("not shown: logs/made.txt (ignored, new)", out)
        self.assertNotIn("not shown: logs/ ", out)
        self.assertNotIn("a.log", out)


class ExactBytes(Repo):
    """R23.3: undo gives back the bytes that were there, whatever git would convert."""

    def put(self, rel, data):
        with open(self.path(rel), "wb") as f:
            f.write(data)

    def data(self, rel):
        with open(self.path(rel), "rb") as f:
            return f.read()

    def round_trip(self, rel, before):
        self.put(rel, before)
        since, _ = self.snapshot()
        self.put(rel, before + b"agent\n")
        finished, out = self.diff(since)
        self.assertIn(f"changed: {rel}", out)
        self.assertEqual(self.undo(since, finished), [f"restored: {rel}"])
        self.assertEqual(self.data(rel), before)

    def test_autocrlf_leaves_the_users_line_endings(self):
        self.git("config", "core.autocrlf", "true")
        for before in (b"lf\nuser\n", b"crlf\r\nuser\r\n", b"mixed\r\nuser\n"):
            with self.subTest(before=before):
                self.round_trip("notes.txt", before)

    def test_text_auto_leaves_the_users_line_endings(self):
        self.write(".gitattributes", "* text=auto\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "attributes")
        for rel in ("notes.txt", "untracked.txt"):
            with self.subTest(rel=rel):
                self.round_trip(rel, b"crlf\r\nuser\r\n")

    def test_safecrlf_does_not_stop_the_snapshot(self):
        self.git("config", "core.autocrlf", "true")
        self.git("config", "core.safecrlf", "true")
        self.round_trip("notes.txt", b"lf\nuser\n")

    def test_a_change_of_line_endings_alone_is_a_change(self):
        self.git("config", "core.autocrlf", "true")
        since, _ = self.snapshot()
        self.put("notes.txt", b"notes\r\n")
        finished, out = self.diff(since)
        self.assertIn("changed: notes.txt", out)
        self.undo(since, finished)
        self.assertEqual(self.data("notes.txt"), b"notes\n")


class HiddenFromGit(Repo):
    """R23.3: a file git is told to overlook is still seen and put back."""

    FLAGS = ("--skip-worktree", "--assume-unchanged")

    def test_an_agent_edit_is_shown_and_undone(self):
        for flag in self.FLAGS:
            with self.subTest(flag=flag):
                self.git("update-index", flag, "notes.txt")
                since, listed = self.snapshot()
                self.assertEqual(listed, [])
                self.write("notes.txt", "agent\n")
                finished, out = self.diff(since)
                self.assertIn("changed: notes.txt", out)
                self.assertIn("+agent", out)
                self.assertEqual(self.undo(since, finished), ["restored: notes.txt"])
                self.assertEqual(self.text("notes.txt"), "notes\n")
                self.git("update-index", "--no-" + flag[2:], "notes.txt")

    def test_the_users_own_change_is_listed_and_kept(self):
        for flag in self.FLAGS:
            with self.subTest(flag=flag):
                self.git("update-index", flag, "notes.txt")
                self.write("notes.txt", "users\n")
                since, listed = self.snapshot()
                self.assertEqual(listed, ["uncommitted: notes.txt"])
                self.write("notes.txt", "users\nagent\n")
                finished, _ = self.diff(since)
                self.undo(since, finished)
                self.assertEqual(self.text("notes.txt"), "users\n")
                self.write("notes.txt", "notes\n")
                self.git("update-index", "--no-" + flag[2:], "notes.txt")

    def test_a_deleted_file_comes_back(self):
        for flag in self.FLAGS:
            with self.subTest(flag=flag):
                self.git("update-index", flag, "notes.txt")
                since, _ = self.snapshot()
                os.remove(self.path("notes.txt"))
                finished, out = self.diff(since)
                self.assertIn("changed: notes.txt", out)
                self.undo(since, finished)
                self.assertEqual(self.text("notes.txt"), "notes\n")
                self.git("update-index", "--no-" + flag[2:], "notes.txt")

    def test_a_file_left_out_by_sparse_checkout_is_no_change(self):
        self.git("update-index", "--skip-worktree", "notes.txt")
        os.remove(self.path("notes.txt"))
        since, listed = self.snapshot()
        self.assertEqual(listed, [])
        self.write("app.py", "tweaked\n")
        finished, out = self.diff(since)
        self.assertNotIn("notes.txt", out)
        self.assertEqual(self.undo(since, finished), ["restored: app.py"])
        self.assertFalse(os.path.exists(self.path("notes.txt")))


class Skill(unittest.TestCase):
    """The rules are written. Whether Claude follows them is the headless runs' job."""

    def setUp(self):
        self.text = read(SKILL)

    def test_frontmatter_name(self):
        self.assertRegex(self.text, r"\A---\nname: tweak\n")

    def test_takes_fixes_changes_and_additions(self):
        """R23.2, D55."""
        size = step(self.text, "Check the size")
        self.assertRegex(size, r"(?i)addition, including one that needs a new capability")
        self.assertNotRegex(self.text, r"(?i)new capability[^\n]*stops here")

    def test_clearly_too_big_is_the_users_choice(self):
        size = step(self.text, "Check the size")
        self.assertRegex(size, r"(?i)clearly too big[^\n]*let the user choose")
        self.assertRegex(size, r"(?i)go ahead as a tweak anyway[^\n]*full planning flow")
        self.assertRegex(size, r"(?i)change no file and start no agent before they answer")

    def test_no_standing_go_ahead_question(self):
        say = step(self.text, "See what is already changed, then start")
        self.assertRegex(say, r"(?i)don't wait for a go-ahead")
        self.assertRegex(say, r"(?i)read more than one way")
        self.assertRegex(say, r"(?i)uncommitted changes[^\n]*ask before")

    def test_one_agent_writes_on_the_writer_model(self):
        """R23.5, D63."""
        self.assertRegex(self.text, r"Start one agent[^\n]*`tweak's writer`[^\n]*§ Agent models[^\n]*passing the model")
        self.assertRegex(self.text, r"(?i)never edit the code yourself")

    def test_never_commits_and_shows_only_its_own_diff(self):
        """R23.3, D56, D68."""
        self.assertRegex(self.text, r"(?i)never commit")
        self.assertIn('tweak_diff.py', self.text)
        for command in ("snapshot", "diff <id>", "undo <id> <finished>", "--leave"):
            self.assertIn(command, self.text)

    def test_asks_before_editing_an_uncommitted_file(self):
        """D68."""
        self.assertRegex(self.text, r"(?i)uncommitted changes[^\n]*ask (first|before)")

    def test_asks_when_tests_fail_or_the_change_is_too_big(self):
        """D55, D69."""
        self.assertRegex(self.text, r"(?i)\*\*Tests still fail\*\*[^\n]*ask the user")
        self.assertRegex(self.text, r"(?i)\*\*Too big\*\*[^\n]*ask the user[^\n]*undo")

    def test_keeps_the_agent_out_of_ignored_files_and_states_the_limit(self):
        self.assertRegex(self.text, r"> Make one code change[^\n]*Don't edit or create ignored files")
        self.assertRegex(self.text, r"(?i)ignored files[^\n]*neither shown nor restored")

    def test_says_when_the_project_has_no_tests(self):
        self.assertRegex(self.text, r"(?i)no tests[^\n]*say so")

    def test_never_offers_jumppoint(self):
        self.assertRegex(self.text, r"(?i)no JUMPPOINT offer")

    def test_plugin_root_fallback(self):
        self.assertIn("If `${CLAUDE_PLUGIN_ROOT}` is empty, the plugin root is the folder "
                      "two levels above this SKILL.md.", self.text)


def step(text, title):
    m = re.search(rf"^### \d+\. {title}\n(.*?)(?=^### |^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


class Conflicts(unittest.TestCase):
    """The user's decision: a change that alters or conflicts with a requirement is
    shown to them with options, before any code or docs are written."""

    def setUp(self):
        self.text = read(SKILL)
        self.step = step(self.text, "Compare with the requirements")

    def test_compared_before_the_agent_starts(self):
        titles = re.findall(r"^### \d+\. (.*)$", self.text, re.M)
        self.assertLess(titles.index("Compare with the requirements"), titles.index("Hand it to one agent"))
        self.assertLess(titles.index("Compare with the requirements"), titles.index("Update the docs"))
        self.assertRegex(self.step, r"grep -nE")

    def test_no_conflict_means_no_question(self):
        self.assertRegex(self.step, r"(?i)no conflict means no question")

    def test_compared_again_once_before_anything_is_shown(self):
        check = step(self.text, "Check the diff yourself, then show it")
        self.assertRegex(check, r"(?i)\*\*Conflict:\*\*[^\n]*stop with `undo")
        self.assertNotIn("Compare again", step(self.text, "Update the docs"))

    def test_says_what_differs_and_offers_the_choices(self):
        self.assertRegex(self.step, r"(?i)the row's ID, its current text[^\n]*what differs")
        for choice in (r"(?i)reword the row through amend", r"(?i)adjust the tweak", r"(?i)\bstop\b"):
            self.assertRegex(self.step, choice)
        self.assertRegex(self.step, r"(?i)never decide[^\n]*silently")


class DocsStep(unittest.TestCase):
    """R23.4, D57, D64, D69."""

    def setUp(self):
        self.step = step(read(SKILL), "Update the docs")

    def test_only_after_tests_pass_or_the_users_answer(self):
        self.assertRegex(self.step, r"(?i)only after the tests passed, or after the user's answer")

    def test_leaves_docs_alone_when_no_requirement_changed(self):
        self.assertRegex(self.step, r"(?i)bug fix[^\n]*leave `docs/` untouched")

    def test_amend_owns_the_add_child_call(self):
        """tweak hands the docs to amend and never calls amend.py --add-child itself,
        so the flag is matched in amend, which tweak's step names."""
        self.assertNotIn("--add-child", read(SKILL))
        amend = read(os.path.join(ROOT, "skills", "amend", "SKILL.md"))
        self.assertIn("--add-child", amend.split("### A new child row", 1)[1])
        self.assertIn("§ When tweak runs amend", self.step)

    def test_amend_rewords_adds_a_row_or_adds_a_capability(self):
        self.assertRegex(self.step, r"(?i)rewords a row, adds a child row[^\n]*adds a new capability")

    def test_asks_the_why_only_when_the_request_gives_none(self):
        self.assertRegex(self.step, r"(?i)ask for it only when the request gives none")

    def test_goes_through_amend_then_tags_the_row(self):
        self.assertIn("budhilthijm-skills:amend", self.step)
        self.assertRegex(self.step, r"child row")
        self.assertRegex(self.step, r"update_status\.py\S* --docs docs --row")
        self.assertRegex(self.step, r"`✅`[^\n]*acceptance[^\n]*ran[^\n]*passed[^\n]*`🔵`")

    def test_no_requirements_and_no_jumppoint(self):
        self.assertRegex(self.step, r"(?i)no `docs/REQUIREMENTS\.md`[^\n]*no docs were updated")
        self.assertRegex(read(SKILL), r"(?i)no JUMPPOINT offer")


class AmendUnderTweak(unittest.TestCase):
    def setUp(self):
        text = read(os.path.join(ROOT, "skills", "amend", "SKILL.md"))
        m = re.search(r"^## When tweak runs amend\n(.*?)(?=^## |\Z)", text, re.M | re.S)
        self.section = m.group(1) if m else ""

    def test_no_jumppoint_offer(self):
        self.assertRegex(self.section, r"(?i)skip step 11")

    def test_a_new_child_writes_no_stale_flags_and_is_not_placed_in_a_phase(self):
        self.assertRegex(self.section, r"(?i)new child row or capability[^\n]*skip steps 6[^\n]*8")
        self.assertRegex(self.section, r"(?i)no stale flag")

    def test_a_reword_was_previewed(self):
        self.assertRegex(self.section, r"(?i)reword[^\n]*amend\.py `--dry-run`[^\n]*propagate\.py[^\n]*without `--flag`")

    def test_a_reword_is_still_flagged(self):
        self.assertRegex(self.section, r"(?i)reword[^\n]*step 6[^\n]*flag")

    def test_conventions_names_the_exception(self):
        text = read(os.path.join(ROOT, "templates", "CONVENTIONS.md"))
        offer = text.split("## Offer protocol", 1)[1].split("\n## ", 1)[0]
        self.assertRegex(offer, r"\*\*tweak's exception\*\*[^\n]*amend[^\n]*no offer")


class BlastRadius(unittest.TestCase):
    """A reword's stale flags and updates are shown before the user approves it."""

    def setUp(self):
        self.text = read(SKILL)

    def test_previewed_with_amends_scripts_before_the_user_picks(self):
        compare = step(self.text, "Compare with the requirements")
        self.assertRegex(compare, r"amend\.py\S* --docs docs --change [^\n]*--dry-run")
        preview = re.search(r"^python3 [^\n]*propagate\.py[^\n]*$", compare, re.M)
        self.assertIsNotNone(preview)
        self.assertNotIn("--flag", preview.group(0))
        self.assertRegex(compare, r"(?i)every phase and task[^\n]*stale")

    def test_previewed_docs_count_as_docs_the_tweak_writes(self):
        """D68."""
        say = step(self.text, "See what is already changed, then start")
        self.assertRegex(say, r"Docs the tweak will write count too[^\n]*GLOSSARY[^\n]*phase doc[^\n]*task file[^\n]*preview")

    def test_writer_reads_no_docs_beyond_its_brief(self):
        self.assertRegex(self.text, r"> Make one code change[^\n]*Don't read anything under `docs/` beyond")


class SelfCheck(unittest.TestCase):
    """D74: tweak checks the finished diff itself before showing it."""

    def setUp(self):
        self.text = read(SKILL)
        self.check = step(self.text, "Check the diff yourself, then show it")

    def test_after_the_agent_and_before_the_docs(self):
        titles = re.findall(r"^### \d+\. (.*)$", self.text, re.M)
        at = titles.index("Check the diff yourself, then show it")
        self.assertLess(titles.index("Check the result"), at)
        self.assertLess(at, titles.index("Update the docs"))

    def test_compares_with_the_request_and_the_rows(self):
        self.assertRegex(self.check, r"(?i)against the request[^\n]*extra")
        self.assertRegex(self.check, r"(?i)against the requirements[^\n]*grep the rows")
        self.assertRegex(self.check, r"(?i)needs to work isn't extra[^\n]*input checks[^\n]*test the agent added")
        self.assertRegex(self.check, r"(?i)missing[^\n]*send the same agent on[^\n]*check again")

    def test_the_exact_block(self):
        self.assertIn("Asked:     <the request in a few words>\nChanged:   <files>\n"
                      "Extra:     <what wasn't asked for, or none>\nConflicts: <row IDs, or none>", self.check)
        self.assertRegex(self.check, r"Done when the reply opens with the `Asked:`")

    def test_asks_before_done_or_docs(self):
        self.assertRegex(self.check, r"(?i)don't call the work done or touch docs until they answer")
        self.assertRegex(self.check, r"(?i)\*\*Extra:\*\* keep it, adjust it[^\n]*undo")

    def test_no_announcement_rule_is_left(self):
        self.assertNotIn("Changing:", self.text)
        self.assertNotRegex(self.text, r"(?i)announc|say what will change|say in a line")

    def test_says_when_it_asks_before_coding(self):
        say = step(self.text, "See what is already changed, then start")
        self.assertRegex(say, r"Besides a clearly too-big request[^\n]*conflict[^\n]*only in these two cases")


class FilesTheAgentDidNotReport(unittest.TestCase):
    """R23.3, D68: what the user edits while the agent runs is not the agent's to undo."""

    def setUp(self):
        self.result = step(read(SKILL), "Check the result")

    def test_compared_with_the_agents_files_and_asked_about(self):
        self.assertRegex(self.result, r"`changed:` path[^\n]*files the agent reported")
        self.assertRegex(self.result, r"(?i)possibly (yours|theirs)[^\n]*ask")
        self.assertRegex(self.result, r"(?i)theirs[^\n]*`--leave`")
        self.assertRegex(self.result, r"(?i)no `undo` before they answer")


class LongDiffs(unittest.TestCase):
    def test_each_files_diff_is_whole_or_the_files_are_named(self):
        check = step(read(SKILL), "Check the diff yourself, then show it")
        self.assertRegex(check, r"(?i)each file's diff whole")
        self.assertRegex(check, r"(?i)too long[^\n]*name the changed files")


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


class DraftedWordingLabel(unittest.TestCase):
    """The exact label is given in a sample, so there is nothing to paraphrase."""

    def test_tweak_prints_it_on_the_reword_option_and_at_approval(self):
        text = read(SKILL)
        compare = step(text, "Compare with the requirements")
        self.assertRegex(compare, r"(?m)^\s*AI-generated suggestion for R2\.1:$")
        self.assertRegex(compare, r"word for word\*?\*? \(`CONVENTIONS\.md` § AI-generated suggestions\)")
        self.assertIn("`AI-generated suggestion for <ID>:`", step(text, "Update the docs"))

    def test_amend_prints_it_wherever_it_shows_a_draft(self):
        text = read(os.path.join(ROOT, "skills", "amend", "SKILL.md"))
        shown = text.split("## Showing drafted wording\n", 1)[1].split("\n## ", 1)[0]
        self.assertRegex(shown, r"(?m)^AI-generated suggestion for <ID>:$")
        self.assertIn("§ AI-generated suggestions", shown)
        self.assertEqual(text.count("as in § Showing drafted wording"), 4)


class ReadmeRow(unittest.TestCase):
    def test_row_is_built(self):
        row = re.search(r"^\| `tweak` \|.*\| `✅` \|$", read(os.path.join(ROOT, "README.md")), re.M)
        self.assertIsNotNone(row)


if __name__ == "__main__":
    unittest.main()
