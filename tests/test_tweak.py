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

    def state(self):
        """What a run must leave as it was: HEAD, the stash list and the index."""
        return (self.git("rev-parse", "HEAD"), self.git("stash", "list"),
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
        out = self.run_script("diff", tree).stdout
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
        out = self.run_script("diff", tree).stdout
        self.assertIn("+tweaked", out)
        self.assertNotIn("+users own edit", out)

    def test_nothing_changed(self):
        tree, _ = self.snapshot()
        self.assertEqual(self.run_script("diff", tree).stdout, "no changes\n")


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
        before = self.state()
        r = self.run_script("undo", tree)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.text("app.py"), mine)
        self.assertEqual(self.text("scratch.txt"), "mine\n")
        self.assertEqual(self.text("notes.txt"), "notes\n")
        self.assertFalse(os.path.exists(os.path.join(self.dir, "test_new.py")))
        self.assertEqual(self.state(), before)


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
        for command in ("snapshot", "diff <id>", "undo <id>"):
            self.assertIn(command, self.text)

    def test_asks_before_editing_an_uncommitted_file(self):
        """D68."""
        self.assertRegex(self.text, r"(?i)uncommitted changes[^\n]*ask (first|before)")

    def test_asks_when_tests_fail_or_the_change_is_too_big(self):
        """D55, D69."""
        self.assertRegex(self.text, r"(?i)\*\*Tests still fail\*\*[^\n]*ask the user")
        self.assertRegex(self.text, r"(?i)\*\*Too big\*\*[^\n]*ask the user")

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
