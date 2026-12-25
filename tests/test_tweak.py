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


class Skill(unittest.TestCase):
    """The rules are written. Whether Claude follows them is the headless runs' job."""

    def setUp(self):
        self.text = read(SKILL)

    def test_frontmatter_name(self):
        self.assertRegex(self.text, r"\A---\nname: tweak\n")

    def test_new_capability_stops_and_names_the_full_flow(self):
        """R23.2, D55."""
        self.assertRegex(self.text, r"(?i)new capability[^\n]*change no file[^\n]*start no agent")
        for name in ("grill-requirements", "to-plan", "to-phase-doc", "to-tasks", "implement-phase"):
            self.assertIn(name, self.text)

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
        self.assertRegex(self.text, r"(?i)\*\*Too big\*\*[^\n]*ask the user")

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


class ReadmeRow(unittest.TestCase):
    def test_row_is_built(self):
        row = re.search(r"^\| `tweak` \|.*\| `✅` \|$", read(os.path.join(ROOT, "README.md")), re.M)
        self.assertIsNotNone(row)


if __name__ == "__main__":
    unittest.main()
