#!/usr/bin/env python3
"""Print the models this project's agents start on (CONVENTIONS § Agent models).

Run from the project root. It reads docs/REQUIREMENTS.md and prints `writers: <model>`
and `reviewers: <model>`, then one `ignored …` line per malformed override line.
"""
import re

DEFAULTS = ("sonnet", "opus")  # writers, reviewers: the table's (D58)
# Only a decision line counts (`- **D<n>:** Agent models: …`), as for the merge mode (D49),
# so prose that mentions `Agent models:` (D66 itself, a table row) is neither read nor reported.
LINE_RE = re.compile(r"^- \*\*D\d+:\*\* Agent models: (.*?)\s*$", re.M)
VALUE_RE = re.compile(r"writers ([\w-]+), reviewers ([\w-]+)")


def agent_models(requirements):
    """(writers, reviewers, ignored lines): the last well-formed override wins (D66)."""
    models, ignored = DEFAULTS, []
    for found in LINE_RE.finditer(requirements):
        value = found.group(1).rstrip(".")
        exact = VALUE_RE.fullmatch(value)
        if exact:
            models = exact.groups()
        else:
            ignored.append(value)
    return (*models, ignored)


def main():
    try:
        with open("docs/REQUIREMENTS.md", encoding="utf-8") as f:
            requirements = f.read()
    except FileNotFoundError:
        requirements = ""
    writers, reviewers, ignored = agent_models(requirements)
    print(f"writers: {writers}")
    print(f"reviewers: {reviewers}")
    for value in ignored:
        print(f"ignored `Agent models: {value}`: not `writers <model>, reviewers <model>`")


if __name__ == "__main__":
    main()
