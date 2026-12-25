#!/usr/bin/env python3
"""Suggested next steps in JUMPPOINT (phase 07 task 05: R9.5, R10.2, N1.1; D48, D60, D67).

Static checks of the skills and templates, and tests of tests/check-jumppoint.py on a fixture
from tests/make-jumppoint-relay-fixture.sh.
"""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read(rel):
    return (ROOT / rel).read_text()


def section(text, heading):
    return re.search(rf"^##+ {re.escape(heading)}\n(.*?)(?=^##+ |\Z)", text, re.M | re.S).group(1)


class OneRelayInThreePlaces(unittest.TestCase):
    """The offer protocol, implement-phase's relay and update-jumppoint describe the same relay."""

    def setUp(self):
        self.places = {
            "offer protocol": section(read("templates/CONVENTIONS.md"), "Offer protocol"),
            "implement-phase": section(read("skills/implement-phase/SKILL.md"), "5. JUMPPOINT on the phase branch"),
            "update-jumppoint": section(read("skills/update-jumppoint/SKILL.md"), "3. Ask the user for the next step"),
        }

    def test_implement_phase_points_to_the_protocol(self):
        """D19: it keeps the pointer and only what differs, the brief."""
        body = self.places.pop("implement-phase")
        self.assertRegex(body, r"§ Offer protocol step 4")
        self.assertIn("AI-generated suggested next steps", body)
        self.assertNotRegex(body, r"(?i)one question|3–4 numbered")

    def test_same_relay(self):
        del self.places["implement-phase"]
        for name, body in self.places.items():
            for what, pattern in [
                ("first reply holds the proposals", r"`AI-generated suggested next steps:`"),
                ("3–4 of them", r"3–4"),
                ("each with its command", r"command"),
                ("one question", r"(?i)one question"),
                ("pick or own text is the main step", r"(?i)main step"),
                ("the rest are alternatives", r"(?i)alternatives"),
            ]:
                with self.subTest(place=name, what=what):
                    self.assertRegex(body, pattern)
            with self.subTest(place=name, what="no single-proposal wording"):
                self.assertNotRegex(body, r"(?i)(proposed|suggested) next step\b(?!s)")

    def test_at_most_three_alternatives(self):
        self.assertRegex(self.places["update-jumppoint"], r"(?i)own text.*at most three")


class AllDoneStillProposes(unittest.TestCase):
    def test_every_phase_done_has_main_step_and_alternatives(self):
        self.assertRegex(read("skills/update-jumppoint/SKILL.md"),
                         r"(?i)every phase is `✅`.*main step and (the )?alternatives")
        self.assertRegex(read("templates/JUMPPOINT.md"),
                         r"(?i)every phase is `✅`.*main step and (the )?alternatives")


class GatherShowsEveryStep(unittest.TestCase):
    def setUp(self):
        self.text = read("skills/gather-jumppoint/SKILL.md")

    def test_brief_lists_main_and_alternatives(self):
        brief = section(self.text, "4. Brief the user")
        self.assertRegex(brief, r"(?i)main step.*every alternative.*command")

    def test_both_labels_for_the_alternatives_are_read(self):
        self.assertRegex(self.text, r"`Alternatives \(AI-generated suggestions\)`, or `Alternatives`")

    def test_old_form_is_still_briefed(self):
        self.assertRegex(self.text, r"(?i)old form.*one next action")


class AiGeneratedWording(unittest.TestCase):
    def test_the_rule_is_stated_once_in_conventions(self):
        body = section(read("templates/CONVENTIONS.md"), "AI-generated suggestions")
        self.assertRegex(body, r"is called an AI-generated suggestion")

    def test_the_users_main_step_is_not_marked(self):
        template = read("templates/JUMPPOINT.md")
        self.assertIn("- **Alternatives (AI-generated suggestions):**", template)
        self.assertRegex(template, r"(?m)^- \*\*Next action:\*\*")


class ReadmeRows(unittest.TestCase):
    def test_both_rows_say_next_steps(self):
        readme = read("README.md")
        for name in ("update-jumppoint", "gather-jumppoint"):
            with self.subTest(name):
                row = re.search(rf"^\| `{name}` \|.*$", readme, re.M).group(0)
                self.assertRegex(row, r"next steps")


MAIN = "- **Next action:** Write phase 02's doc: `/budhilthijm-skills:to-phase-doc 02`."
ALTS = [
    "  - Scope more work: `/budhilthijm-skills:grill-requirements`",
    "  - Promote sync: `/budhilthijm-skills:amend S1 to In-Scope`",
    "  - Try the list layout: `/budhilthijm-skills:prototype list layout`",
]


def jumppoint(main=MAIN, alts=ALTS[:2]):
    skeleton = re.search(r"```markdown\n(.*?)\n```", read("templates/JUMPPOINT.md"), re.S).group(1)
    nxt = "\n".join(["## Next", "",
                     "- **Phase 02: List:** `⬜`, blocked by nothing. Closes R2. See [PLAN.md § 02](PLAN.md#02-list).",
                     main, "- **Alternatives (AI-generated suggestions):**", *alts, "- **After that:** nothing.", "", ""])
    text = re.sub(r"^## Next\n.*?(?=^## )", nxt, skeleton, flags=re.M | re.S)
    text = re.sub(r"^<O-ids.*$", "None blocking.", text, flags=re.M)
    text = re.sub(r"^\| \[(flows/INDEX|VISUAL-IDENTITY)\.md\].*\n", "", text, flags=re.M)
    text = text.replace("[flows/INDEX.md](flows/INDEX.md)", "`flows/INDEX.md`")
    return text


class CheckJumppoint(unittest.TestCase):
    """tests/check-jumppoint.py: one main step and 2–3 alternatives, each with a command."""

    def run_check(self, text):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["bash", str(ROOT / "tests/make-jumppoint-relay-fixture.sh"), d],
                           check=True, capture_output=True)
            (Path(d) / "docs/JUMPPOINT.md").write_text(text)
            return subprocess.run([sys.executable, str(ROOT / "tests/check-jumppoint.py"), f"{d}/docs"],
                                  capture_output=True, text=True)

    def test_two_and_three_alternatives_pass(self):
        for n in (2, 3):
            with self.subTest(n=n):
                r = self.run_check(jumppoint(alts=ALTS[:n]))
                self.assertEqual(r.returncode, 0, r.stdout)

    def test_the_old_alternatives_label_still_passes(self):
        text = jumppoint().replace("**Alternatives (AI-generated suggestions):**", "**Alternatives:**")
        r = self.run_check(text)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_wrong_count_or_missing_command_fails(self):
        for name, text in [
            ("one alternative", jumppoint(alts=ALTS[:1])),
            ("four alternatives", jumppoint(alts=ALTS + ALTS[:1])),
            ("alternative without a command", jumppoint(alts=[ALTS[0], "  - Scope more work"])),
            ("main step without a command", jumppoint(main="- **Next action:** Write the doc.")),
        ]:
            with self.subTest(name):
                self.assertNotEqual(self.run_check(text).returncode, 0)


if __name__ == "__main__":
    unittest.main()
