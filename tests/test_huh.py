"""Static checks for phase 06 task 12: the huh skill (R20.1) and the pointers to
CONVENTIONS § Free-text answers (R20.2).

Run: python3 -m unittest tests/test_huh.py
"""
import glob
import os
import re
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = sorted(glob.glob(os.path.join(ROOT, "skills", "*", "SKILL.md")))
HUH = os.path.join(ROOT, "skills", "huh", "SKILL.md")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def notice():
    readme = read(os.path.join(ROOT, "README.md"))
    m = re.search(r"^## NOTICE\n(.*?)(?=^## |\Z)", readme, re.M | re.S)
    return m.group(1) if m else ""


class HuhNamesItsOrigin(unittest.TestCase):
    """R20.1: the SKILL names its origin and README NOTICE lists it."""

    def test_skill_names_wait_what(self):
        self.assertRegex(read(HUH), r"(?m)^_Adapted from Matt Pocock's `wait-what` "
                                    r"skill \(MIT; see README § NOTICE and LICENSE\)\. ")

    def test_notice_lists_huh_and_wait_what(self):
        body = notice()
        self.assertIn("huh", body)
        self.assertIn("wait-what", body)


class HuhRepitchRules(unittest.TestCase):
    """R20.1: re-pitch the last message in plain words, with context and GLOSSARY terms."""

    def setUp(self):
        self.text = read(HUH)

    def test_auto_triggering_description_means_no_disable_flag(self):
        """The description says when to use it ("Use when the user ... says they're lost"),
        so the model may invoke it: no disable-model-invocation."""
        self.assertNotIn("disable-model-invocation", self.text.split("\n---\n", 1)[0])

    def test_empty_plugin_root_fallback(self):
        self.assertIn("${CLAUDE_PLUGIN_ROOT}", self.text)
        self.assertRegex(self.text, r"If `\$\{CLAUDE_PLUGIN_ROOT\}` is empty, the plugin root is the folder "
                                    r"two levels above this SKILL\.md")

    def test_frontmatter_name(self):
        self.assertRegex(self.text, r"(?m)\A---\nname: huh\n")

    def test_uses_glossary_terms(self):
        self.assertIn("docs/GLOSSARY.md", self.text)
        self.assertRegex(self.text, r"GLOSSARY terms")

    def test_gives_context(self):
        self.assertRegex(self.text, r"(?i)context")

    def test_plain_words(self):
        self.assertRegex(self.text, r"(?i)plain words")

    def test_points_to_free_text_rule(self):
        self.assertIn("§ Free-text answers", self.text)


# A skill asks the user a question when it uses AskUserQuestion or tells the agent to ask
# ("ask which phase", "ask the user", "ask if ...", "Then ask:"). The frontmatter is left
# out, so "when the user asks ..." in a description doesn't count.
ASKS = re.compile(r"AskUserQuestion|\bask (which|the user|if|whether|before)\b|^Then ask:", re.I | re.M)


def body(text):
    return re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)


def asks_the_user(text):
    return ASKS.search(body(text)) is not None


class QuestionSkillsPointToFreeTextRule(unittest.TestCase):
    """R20.2: every SKILL.md that asks the user a question points to the free-text rule,
    with or without AskUserQuestion."""

    def test_detects_plain_asks(self):
        self.assertTrue(asks_the_user("If they name none, ask which phase."))
        self.assertTrue(asks_the_user("Then ask:\n"))
        self.assertTrue(asks_the_user("stop and ask the user."))
        self.assertFalse(asks_the_user("---\ndescription: when the user asks where things stand\n---\nRead-only."))

    def test_pointer(self):
        askers = [p for p in SKILLS if asks_the_user(read(p))]
        self.assertTrue(askers)
        for path in askers:
            with self.subTest(skill=os.path.basename(os.path.dirname(path))):
                self.assertIn("§ Free-text answers", read(path))


class NoticeCheckScript(unittest.TestCase):
    """The README/NOTICE check script passes."""

    def test_script_passes(self):
        r = subprocess.run(["bash", os.path.join(ROOT, "tests", "check-readme-notice.sh")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
