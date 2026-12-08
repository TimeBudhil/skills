"""Static checks for phase 06 task 14: the front-end offers and to-phase-doc's reads
(R16.4, R18.2, R18.3, R21.5, R21.6; D34, D38).

The fixture-run half of R16.4 and N1.6 is tests/check-prototype.py --visual-identity,
run by tests/run-prototype-ui.sh.

Run: python3 -m unittest tests/test_front_end_offers.py
"""
import glob
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROTO = os.path.join(ROOT, "skills", "prototype")
SKILLS = sorted(glob.glob(os.path.join(ROOT, "skills", "*", "SKILL.md")))


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def section(text, heading, level="##"):
    """The body of the `<level> <heading>` section (heading matched as a prefix), up to the next
    heading of the same or a higher level."""
    stop = "#" * (len(level) - 1)
    stop_re = rf"^#{{1,{len(level)}}} " if stop else r"^# "
    m = re.search(rf"^{level} {re.escape(heading)}[^\n]*\n(.*?)(?={stop_re}|\Z)", text, re.M | re.S)
    return m.group(1) if m else None


def process_steps(text):
    """`### N. Title` steps of the Process section, as (title, body) in order."""
    body = section(text, "Process")
    return re.findall(r"^### \d+\. ([^\n]*)\n(.*?)(?=^### |\Z)", body or "", re.M | re.S)


class VisualIdentityOffer(unittest.TestCase):
    """R16.4, D34: prototype's UI branch offers to write or update VISUAL-IDENTITY after a pick."""

    def setUp(self):
        self.skill = read(os.path.join(PROTO, "SKILL.md"))
        self.ui = read(os.path.join(PROTO, "UI.md"))

    def test_ui_branch_offers_after_the_pick(self):
        steps = re.findall(r"^### \d+\. ([^\n]*)\n(.*?)(?=^### |^## |\Z)",
                           section(self.ui, "Process"), re.M | re.S)
        titles = [t for t, _ in steps]
        offer = [i for i, (t, b) in enumerate(steps) if "VISUAL-IDENTITY" in b and re.search(r"(?i)offer", b)]
        self.assertTrue(offer, "no UI step offers VISUAL-IDENTITY")
        verdict = titles.index("Record the verdict")
        self.assertGreaterEqual(offer[0], verdict, "the offer comes before the pick is recorded")
        self.assertRegex(steps[offer[0]][1], r"(?i)write or update")

    def test_skill_step_offers_visual_identity_only_for_a_ui_pick(self):
        steps = process_steps(self.skill)
        hits = [(t, b) for t, b in steps if "VISUAL-IDENTITY" in t]
        self.assertEqual(len(hits), 1, "one SKILL step is the VISUAL-IDENTITY offer")
        title, body = hits[0]
        self.assertRegex(body, r"(?i)UI branch")
        self.assertRegex(body, r"(?i)pick")
        self.assertIn("templates/VISUAL-IDENTITY.md", body)
        self.assertIn("wc -l", body)
        self.assertIn("60", body)
        self.assertIn("Done when", body)

    def test_offer_comes_after_verdict_and_before_jumppoint(self):
        titles = [t for t, _ in process_steps(self.skill)]
        vi = next(i for i, t in enumerate(titles) if "VISUAL-IDENTITY" in t)
        self.assertGreater(vi, titles.index("Record the verdict"))
        self.assertLess(vi, titles.index("Offer JUMPPOINT"))

    def test_writes_list_names_visual_identity_on_yes(self):
        writes = re.search(r"^- \*\*Writes:\*\*(.*)$", self.skill, re.M).group(1)
        self.assertIn("VISUAL-IDENTITY", writes)


class ToFlowsOffer(unittest.TestCase):
    """R21.5, D38: prototype offers to-flows when the run settled a flow."""

    def test_skill_step_offers_to_flows_when_a_flow_was_settled(self):
        steps = process_steps(read(os.path.join(PROTO, "SKILL.md")))
        hits = [(t, b) for t, b in steps if "to-flows" in t]
        self.assertEqual(len(hits), 1, "one SKILL step is the to-flows offer")
        body = hits[0][1]
        self.assertRegex(body, r"(?i)settled a flow")
        self.assertRegex(body, r"(?i)\bask")
        self.assertIn("prototypes/<slug>/", body)
        self.assertIn("Done when", body)

    def test_to_flows_offer_before_jumppoint(self):
        titles = [t for t, _ in process_steps(read(os.path.join(PROTO, "SKILL.md")))]
        tf = next(i for i, t in enumerate(titles) if "to-flows" in t)
        self.assertGreater(tf, titles.index("Record the verdict"))
        self.assertLess(tf, titles.index("Offer JUMPPOINT"))


class NoSkillRequiresVisualIdentity(unittest.TestCase):
    """R18.2, D34: VISUAL-IDENTITY is optional. Every SKILL.md line that names it is an offer,
    a conditional read or a statement that the skill doesn't write it, and none stops or fails
    without it."""

    CONDITIONAL = re.compile(r"(?i)\boffer|when it exists|if it exists|only when|optional|on a yes|on yes"
                             r"|\bno VISUAL-IDENTITY")  # a skill that never writes it
    REQUIRED = re.compile(r"(?i)\b(requires?|must (have|exist)|stops?|refuses?|fails?)\b[^.]*VISUAL-IDENTITY"
                          r"|VISUAL-IDENTITY[^.]*(is required|must exist)")

    def test_every_mention_is_conditional(self):
        for path in SKILLS:
            name = os.path.basename(os.path.dirname(path))
            for line in read(path).splitlines():
                if "VISUAL-IDENTITY" in line and not line.startswith("#"):
                    with self.subTest(skill=name, line=line[:80]):
                        self.assertRegex(line, self.CONDITIONAL)
                        self.assertNotRegex(line, self.REQUIRED)


class OnlyPrototypeOffersVisualIdentity(unittest.TestCase):
    """R18.2 (amended 2026-12-08): only prototype's UI branch offers VISUAL-IDENTITY;
    a greyscale wireframe picks no look, so it makes no offer."""

    OFFER = re.compile(r"(?i)offer[^.]*VISUAL-IDENTITY|VISUAL-IDENTITY[^.]*\boffer")

    def test_only_prototype_offers(self):
        offering = {os.path.basename(os.path.dirname(p)) for p in SKILLS if self.OFFER.search(read(p))}
        self.assertEqual(offering, {"prototype"})

    def test_wireframe_says_it_writes_none(self):
        self.assertRegex(read(os.path.join(ROOT, "skills", "wireframe", "SKILL.md")), r"no VISUAL-IDENTITY")


class ToPhaseDocReads(unittest.TestCase):
    """R18.3, R21.6: to-phase-doc reads VISUAL-IDENTITY only when it exists and the phase touches
    UI, and cites the F-steps that name the phase's R-ids."""

    def setUp(self):
        self.text = read(os.path.join(ROOT, "skills", "to-phase-doc", "SKILL.md"))
        self.budget = section(self.text, "Reading budget")

    def bullet(self, needle):
        for line in self.budget.splitlines():
            if line.startswith("- ") and needle in line:
                return line
        self.fail(f"no reading-budget bullet names {needle}")

    def test_visual_identity_read_conditionally(self):
        line = self.bullet("docs/VISUAL-IDENTITY.md")
        self.assertRegex(line, r"only when it exists")
        self.assertRegex(line, r"(?i)touch(es)? UI")
        self.assertRegex(line, r"(?i)skip")

    def test_flows_read_by_r_id(self):
        line = self.bullet("docs/flows/")
        self.assertRegex(line, r"grep -rn")
        self.assertRegex(line, r"(?i)R-id")
        self.assertRegex(line, r"F<n>\.<m>|F-step")

    def test_write_step_cites_both(self):
        write = dict(process_steps(self.text))["Write"]
        self.assertRegex(write, r"F-step")
        self.assertIn("VISUAL-IDENTITY", write)


class ReadmeDocRows(unittest.TestCase):
    """Task 02's three doc rows sit in README's Docs table, not its Skills table."""

    ROWS = ["`VISUAL-IDENTITY.md`", "`flows/<kind>-<slug>.md`", "`flows/INDEX.md`"]

    def setUp(self):
        readme = read(os.path.join(ROOT, "README.md"))
        self.skills = section(readme, "Skills")
        self.docs = section(readme, "Docs")

    def test_rows_in_docs_table(self):
        for row in self.ROWS:
            with self.subTest(row=row):
                self.assertRegex(self.docs, rf"(?m)^\| {re.escape(row)} \|")
                self.assertNotRegex(self.skills, rf"(?m)^\| {re.escape(row)} \|")


if __name__ == "__main__":
    unittest.main()
