"""Phase 07: check-plan.py's coverage rule for a built row that PLAN doesn't list (D64).

Run: python3 -m unittest tests/test_check_plan.py
"""
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "tests", "check-plan.py")

PLAN = """# Plan

_Last updated: 2026-01-01_

## Phases

| # | Phase | Closes | Goal | Blocked by | Status |
|---|---|---|---|---|---|
| 01 | Calc | {closes} | Sums | none | `🟡` |

**Parallel:** none.

## 01: Calc

- **Closes:** {closes}
- **Why here:** first.
- **Done when:** it adds.
- **Phase doc:** none.

## Not planned

_None._
"""

REQUIREMENTS = """# Requirements

## In-Scope

### R1: Sums `🟡`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R1.1 | Adds | 1+1 is 2 | `⬜` |
| R1.2 | Rounds | 1.5 is 2 | `{tag}` |

### R2: Exports `{tag}`

| ID | Requirement | Acceptance criterion | Status |
|----|-------------|----------------------|--------|
| R2.1 | Exports | a file | `{other}` |

## Stretch

_None._
"""


class BuiltRowCoverage(unittest.TestCase):
    def check(self, tag, closes="R1.1", other="✅"):
        with tempfile.TemporaryDirectory() as d:
            os.mkdir(os.path.join(d, "docs"))
            for name, text in (("PLAN.md", PLAN.format(closes=closes)),
                               ("REQUIREMENTS.md", REQUIREMENTS.format(tag=tag, other=other))):
                with open(os.path.join(d, "docs", name), "w", encoding="utf-8") as f:
                    f.write(text)
            return subprocess.run([sys.executable, SCRIPT, d], capture_output=True, text=True)

    def test_built_or_verified_row_counts_under_its_capabilitys_phase(self):
        for tag in ("🔵", "✅"):
            with self.subTest(tag=tag):
                r = self.check(tag)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_unbuilt_row_in_no_phase_still_fails(self):
        for tag in ("⬜", "🟡"):
            with self.subTest(tag=tag):
                r = self.check(tag)
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("FAIL: R1 not in any phase", r.stdout)

    def test_built_row_needs_a_sibling_that_a_phase_lists(self):
        r = self.check("✅", closes="R9")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("FAIL: R1 not in any phase", r.stdout)

    def test_fully_built_capability_needs_no_phase(self):
        for other in ("🔵", "✅"):
            with self.subTest(other=other):
                r = self.check("✅", other=other)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_unbuilt_capability_in_no_phase_fails(self):
        r = self.check("✅", other="⬜")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("FAIL: R2 not in any phase", r.stdout)


if __name__ == "__main__":
    unittest.main()
