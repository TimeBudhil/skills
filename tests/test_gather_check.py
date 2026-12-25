"""tests/check-gather-jumppoint.py (N4.1) on a hand-made project and transcript.

Pilot (phase 05 task 05): a brief that writes `R2.1–R2.4` names R2.2 and R2.3 too.

Run: python3 -m unittest tests/test_gather_check.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = os.path.join(ROOT, "tests", "check-gather-jumppoint.py")

JUMPPOINT = "# Demo: Jumppoint\n\n## Next\n\n- **Phase 01: Kanji:** `⬜` closes R2.1–R2.4\n"
TASK = """# 01: Kanji tests

**Blocked by:** None (can start immediately)

**Covers:** R2.1, R2.2, R2.3, R2.4

**Status:** `⬜` ready
"""


class GatherCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        tasks = os.path.join(self.tmp, "docs", "phases", "01-kanji", "tasks")
        os.makedirs(tasks)
        for rel, text in (("docs/JUMPPOINT.md", JUMPPOINT), ("docs/phases/01-kanji/phase.md", "# Phase 01\n"),
                          ("docs/phases/01-kanji/tasks/01-kanji-tests.md", TASK)):
            with open(os.path.join(self.tmp, rel), "w", encoding="utf-8") as f:
                f.write(text)
        g = ["git", "-C", self.tmp, "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        subprocess.run(["git", "init", "-q", self.tmp], check=True)
        subprocess.run(g + ["add", "-A"], check=True)
        subprocess.run(g + ["commit", "-qm", "x"], check=True)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def check(self, brief):
        log = os.path.join(self.tmp, "..", os.path.basename(self.tmp) + ".log")
        with open(log, "w", encoding="utf-8") as f:
            f.write(json.dumps({"type": "result", "result": brief}) + "\n")
        r = subprocess.run([sys.executable, CHECK, self.tmp, log], capture_output=True, text=True)
        os.remove(log)
        return r

    def test_each_id_listed_passes(self):
        r = self.check("Phase 01. Task 01 covers R2.1, R2.2, R2.3, R2.4.")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_a_range_names_the_ids_inside_it(self):
        r = self.check("Phase 01. Task 01 covers R2.1–R2.4.")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_fails_when_an_id_is_missing(self):
        r = self.check("Phase 01. Task 01 covers R2.1, R2.3, R2.4.")
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("FAIL  brief names R2.2", r.stdout)

    def test_fails_when_a_suggested_command_is_missing(self):
        """R10.2: the brief lists every suggested step in Next with its command."""
        with open(os.path.join(self.tmp, "docs", "JUMPPOINT.md"), "a", encoding="utf-8") as f:
            f.write("- **Next action:** Build it: `/x:implement-phase 01`.\n- **Alternatives:**\n"
                    "  - Scope more: `/x:grill-requirements`\n")
        subprocess.run(["git", "-C", self.tmp, "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                        "commit", "-qam", "next"], check=True)
        brief = "Phase 01. Task 01 covers R2.1–R2.4. `/x:implement-phase 01`"
        r = self.check(brief)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertIn("FAIL  brief lists `/x:grill-requirements`", r.stdout)
        r = self.check(brief + " `/x:grill-requirements`")
        self.assertEqual(r.returncode, 0, r.stdout)


if __name__ == "__main__":
    unittest.main()
