#!/usr/bin/env python3
"""Prints the gather-jumppoint command to paste into a new window (R9.6, D61).

Usage, from the project root (the folder that holds docs/):
  new_window.py                    after JUMPPOINT is written in this checkout
  new_window.py --branch BRANCH    implement-phase's relay: BRANCH will hold JUMPPOINT, and
                                   implement-phase commits it there

The command names a branch only when this JUMPPOINT isn't on the default branch yet. Read-only.
"""
import argparse
import subprocess

JUMPPOINT = "docs/JUMPPOINT.md"
COMMAND = "/budhilthijm-skills:gather-jumppoint"


def git(*args):
    """stdout without the newline, or None when git fails."""
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def default_branch():
    head = git("symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    if head:
        return head.split("/", 1)[1]
    return "main" if git("rev-parse", "--verify", "-q", "refs/heads/main") else "master"


def line(relay_branch=None):
    plain = f"New window: `{COMMAND}`"
    branch = relay_branch or git("symbolic-ref", "--short", "-q", "HEAD")
    default = default_branch()
    if not branch or branch == default:
        return plain
    on_default = git("rev-parse", "--verify", "-q", f"{default}:./{JUMPPOINT}")
    if on_default and on_default == git("hash-object", JUMPPOINT):
        return plain
    named = f"`{COMMAND} {branch}`"
    if not relay_branch and git("status", "--porcelain", "--", JUMPPOINT):
        return f"New window: commit {JUMPPOINT} on {branch} first, then {named}"
    return f"New window: {named}"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--branch")
    print(line(p.parse_args().branch))
